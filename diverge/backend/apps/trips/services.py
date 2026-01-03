from django.db.models import Sum, F
from django.db import transaction
from django.utils import timezone
from .models import Trip, TripSection, TripActivity, Collaborator
from apps.locations.models import Activity
from datetime import timedelta, datetime

def validate_trip(trip_id):
    """
    Main entry point for trip validation.
    Returns a dict with 'ok' (bool) and 'violations' (list of dicts).
    """
    try:
        trip = Trip.objects.get(pk=trip_id)
    except Trip.DoesNotExist:
        return {'ok': False, 'violations': [{'type': 'system', 'details': 'Trip not found'}]}

    violations = []

    # 1. Overlap Check
    violations.extend(check_overlaps(trip))

    # 2. Daily Capacity Check
    violations.extend(check_daily_limits(trip))

    # 3. Budget Check
    violations.extend(check_budget(trip))

    # 4. City Sequence Check (Basic: check if sections overlap in ways they shouldn't, 
    # but currently sections are date-based. Maybe check if activities in a section 
    # match the section's city?)
    violations.extend(check_city_consistency(trip))

    return {
        'ok': len(violations) == 0,
        'violations': violations
    }

def check_overlaps(trip):
    """
    Detects overlapping activities.
    """
    violations = []
    # Fetch all activities for the trip, ordered by start time
    activities = TripActivity.objects.filter(section__trip=trip).order_by('start_time')
    
    # We can do a pairwise check or a linear scan since they are ordered.
    # Linear scan is O(N).
    
    # Needs to handle activities with no start/end time?
    # Model definition implies start_time/end_time are required.
    
    previous_activity = None
    
    for activity in activities:
        if previous_activity:
            # Check overlap: Start of current < End of previous
            if activity.start_time < previous_activity.end_time:
                violations.append({
                    'type': 'overlap',
                    'date': activity.start_time.date().isoformat(),
                    'details': f"Activity '{activity.activity.name}' overlaps with '{previous_activity.activity.name}'",
                    'activity_ids': [previous_activity.id, activity.id]
                })
        previous_activity = activity
        
    return violations

def check_daily_limits(trip):
    """
    Check if daily total duration exceeds capacity (e.g., 16 hours).
    """
    violations = []
    # Get all activities, group by date.
    # Since start_time is datetime, we iterate in python or complex aggregation.
    # Iteration is fine for typical trip size.
    
    daily_duration = {}
    
    activities = TripActivity.objects.filter(section__trip=trip)
    for activity in activities:
        day = activity.start_time.date()
        duration = (activity.end_time - activity.start_time).total_seconds() / 3600.0 # hours
        daily_duration[day] = daily_duration.get(day, 0) + duration
    
    MAX_DAILY_HOURS = 16.0
    
    for day, total_hours in daily_duration.items():
        if total_hours > MAX_DAILY_HOURS:
            violations.append({
                'type': 'capacity',
                'date': day.isoformat(),
                'details': f"Daily limit exceeded: {total_hours:.1f} hours scheduled (max {MAX_DAILY_HOURS})"
            })
            
    return violations

def check_budget(trip):
    """
    Check if total cost exceeds trip budget.
    """
    violations = []
    
    total_cost = TripActivity.objects.filter(section__trip=trip).aggregate(
        total=Sum('cost_actual')
    )['total'] or 0
    
    if total_cost > trip.budget:
        violations.append({
            'type': 'budget',
            'details': f"Total cost ({total_cost} {trip.currency}) exceeds budget ({trip.budget} {trip.currency})"
        })
        
    return violations

def check_city_consistency(trip):
    """
    Verify that activities in a section actually belong to the section's city.
    """
    violations = []
    sections = trip.sections.all()
    
    for section in sections:
        # Check activities in this section
        mismatched = section.activities.exclude(activity__city=section.city)
        if mismatched.exists():
            names = ", ".join([a.activity.name for a in mismatched])
            violations.append({
                'type': 'location',
                'details': f"Activities in section '{section.city.name}' do not belong to that city: {names}"
            })
            
    return violations

@transaction.atomic
def fork_trip(original_trip, new_owner):
    """
    Create a fork of the trip.
    - Deep copy sections and activities.
    - Set parent_trip.
    - Increment original trip's copy_count (derived or explicit).
    """
    # Create new trip
    new_trip = Trip.objects.create(
        title=f"Fork of {original_trip.title}",
        description=original_trip.description,
        owner=new_owner,
        start_date=original_trip.start_date,
        end_date=original_trip.end_date,
        budget=original_trip.budget,
        currency=original_trip.currency,
        parent_trip=original_trip,
        is_public=False 
    )
    
    # Increment copy count on original
    Trip.objects.filter(pk=original_trip.pk).update(copy_count=F('copy_count') + 1)
    
    # Copy Sections
    for section in original_trip.sections.all():
        new_section = TripSection.objects.create(
            trip=new_trip,
            city=section.city,
            start_date=section.start_date,
            end_date=section.end_date,
            order=section.order
        )
        
        # Copy Activities
        for trip_activity in section.activities.all():
            TripActivity.objects.create(
                section=new_section,
                activity=trip_activity.activity,
                start_time=trip_activity.start_time,
                end_time=trip_activity.end_time,
                cost_actual=trip_activity.cost_actual,
                notes=trip_activity.notes
            )
            
    # Add owner as collaborator? Not strictly necessary if they are the owner.
    Collaborator.objects.create(trip=new_trip, user=new_owner, role=Collaborator.Role.OWNER)
    
    return new_trip

@transaction.atomic
def copy_trip(original_trip, new_owner):
    """
    Create a copy of the trip.
    - Similar to fork but NO parent link (conceptually a clean copy).
    - But requirement says "Each trip tracks popularity via number of copies".
    - So maybe we still track it but don't call it a 'fork' in UI? 
    - Spec says: "Users can COPY... Users can FORK... Each trip tracks popularity via number of copies".
    - Let's treat COPY as "Clone without attribution" but we trigger the popularity counter anyway?
    - Actually, typically 'Copy' means 'Use as template'. 'Fork' means 'Variant'.
    - Let's just implement deep copy. Logic is identical to Fork except `parent_trip` is specific to Fork?
    - Let's update `copy_count` for both.
    """
    new_trip = Trip.objects.create(
        title=f"Copy of {original_trip.title}",
        description=original_trip.description,
        owner=new_owner,
        start_date=original_trip.start_date,
        end_date=original_trip.end_date,
        budget=original_trip.budget,
        currency=original_trip.currency,
        # parent_trip=None, # Clean copy? Or should we track source for analytics? 
        # Spec: "Each trip tracks popularity via number of copies". 
        # So we likely need to relate them OR just increment the counter on the source.
        parent_trip=None, # Clean copy for the user
        is_public=False
    )
    
    # Increment copy count on original
    Trip.objects.filter(pk=original_trip.pk).update(copy_count=F('copy_count') + 1)

    # Copy Sections & Activities (Code reuse possible, but writing out for clarity/separation)
    for section in original_trip.sections.all():
        new_section = TripSection.objects.create(
            trip=new_trip,
            city=section.city,
            start_date=section.start_date,
            end_date=section.end_date,
            order=section.order
        )
        for trip_activity in section.activities.all():
            TripActivity.objects.create(
                section=new_section,
                activity=trip_activity.activity,
                start_time=trip_activity.start_time,
                end_time=trip_activity.end_time,
                cost_actual=trip_activity.cost_actual,
                notes=trip_activity.notes
            )
            
    Collaborator.objects.create(trip=new_trip, user=new_owner, role=Collaborator.Role.OWNER)
    
    return new_trip
