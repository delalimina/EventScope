import uuid
import threading
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.db.models import Q
from datetime import datetime
from .models import Event, SavedEvent, SearchHistory, SearchJob
from .serializers import (
    EventSerializer, SavedEventSerializer, 
    SearchHistorySerializer, EventSearchSerializer, SearchJobSerializer
)
from .scrapers import scrape_linkedin_events


class EventListCreateView(generics.ListCreateAPIView):
    """List all events or create a new event"""
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete an event"""
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def search_events(request):
    """
    Search for events based on criteria with LinkedIn scraping support
    
    Request body:
    {
        "keyword": "child vaccination",
        "platform": "linkedin",
        "start_date": "2025-10-01T00:00:00Z",
        "end_date": "2025-10-31T23:59:59Z",
        "min_duration_minutes": 30,
        "max_duration_minutes": 180,
        "filters": {"location": "Accra"}
    }
    
    Response:
    {
        "status": "ok",
        "platform": "linkedin",
        "results": [...]
    }
    """
    serializer = EventSearchSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    keyword = data.get('keyword') or data.get('keywords')
    platform = data['platform']
    start_date = data.get('start_date')
    end_date = data.get('end_date')
    min_duration = data.get('min_duration_minutes')
    max_duration = data.get('max_duration_minutes')
    filters = data.get('filters', {})
    
    # Save search history
    if request.user.is_authenticated:
        SearchHistory.objects.create(
            user=request.user,
            keywords=keyword,
            platform=platform,
            start_date=start_date or datetime.now(),
            end_date=end_date or datetime.now()
        )
    
    # For LinkedIn: Use the scraper
    if platform == 'linkedin':
        try:
            # Scrape LinkedIn events
            events = scrape_linkedin_events(
                keyword=keyword,
                platform=platform,
                start_date=start_date.isoformat() if start_date else None,
                end_date=end_date.isoformat() if end_date else None,
                min_duration_minutes=min_duration,
                max_duration_minutes=max_duration,
                filters=filters
            )
            
            if not events:
                # Return empty results with message
                return Response({
                    'status': 'ok',
                    'platform': platform,
                    'results': [],
                    'message': 'No events found for your search criteria'
                })
            
            return Response({
                'status': 'ok',
                'platform': platform,
                'results': events
            })
            
        except Exception as e:
            # Log the error and return mock data as fallback
            print(f"Scraping error: {e}")
            mock_events = get_dummy_events(platform, keyword, start_date or datetime.now(), end_date or datetime.now())
            return Response({
                'status': 'ok',
                'platform': platform,
                'results': mock_events,
                'message': 'Using sample results (scraper unavailable)'
            })
    
    # For other platforms or database search
    else:
        # Search in database
        if start_date and end_date:
            events = Event.objects.filter(
                Q(keywords__icontains=keyword) | Q(name__icontains=keyword) | Q(description__icontains=keyword),
                platform=platform,
                start_date__gte=start_date,
                end_date__lte=end_date
            )
        else:
            events = Event.objects.filter(
                Q(keywords__icontains=keyword) | Q(name__icontains=keyword) | Q(description__icontains=keyword),
                platform=platform
            )
        
        # Return dummy data if no events found
        if not events.exists():
            dummy_events = get_dummy_events(platform, keyword, start_date or datetime.now(), end_date or datetime.now())
            return Response({
                'status': 'ok',
                'platform': platform,
                'results': dummy_events,
                'message': 'Showing sample results for demonstration'
            })
        
        event_serializer = EventSerializer(events, many=True)
        return Response({
            'status': 'ok',
            'platform': platform,
            'results': event_serializer.data
        })


class SavedEventListView(generics.ListAPIView):
    """List user's saved events"""
    serializer_class = SavedEventSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return SavedEvent.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def save_event(request):
    """Save an event for the user"""
    event_id = request.data.get('event_id')
    
    if not event_id:
        return Response({'error': 'event_id is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        event = Event.objects.get(id=event_id)
    except Event.DoesNotExist:
        return Response({'error': 'Event not found'}, status=status.HTTP_404_NOT_FOUND)
    
    saved_event, created = SavedEvent.objects.get_or_create(
        user=request.user,
        event=event
    )
    
    if created:
        serializer = SavedEventSerializer(saved_event)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    else:
        return Response({'message': 'Event already saved'}, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def unsave_event(request, event_id):
    """Remove an event from user's saved events"""
    try:
        saved_event = SavedEvent.objects.get(user=request.user, event_id=event_id)
        saved_event.delete()
        return Response({'message': 'Event removed from saved'}, status=status.HTTP_200_OK)
    except SavedEvent.DoesNotExist:
        return Response({'error': 'Saved event not found'}, status=status.HTTP_404_NOT_FOUND)


class SearchHistoryListView(generics.ListAPIView):
    """List user's search history"""
    serializer_class = SearchHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return SearchHistory.objects.filter(user=self.request.user)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_search_job(request, job_id):
    """Get the status and results of a search job"""
    try:
        job = SearchJob.objects.get(job_id=job_id)
        serializer = SearchJobSerializer(job)
        return Response(serializer.data)
    except SearchJob.DoesNotExist:
        return Response(
            {'error': 'Job not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def create_search_job(request):
    """Create an asynchronous search job"""
    serializer = EventSearchSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    keyword = data.get('keyword') or data.get('keywords')
    platform = data['platform']
    
    # Create job
    job_id = str(uuid.uuid4())
    job = SearchJob.objects.create(
        job_id=job_id,
        status='pending',
        platform=platform,
        keywords=keyword,
        filters=data.get('filters', {})
    )
    
    # Start async job processing
    def process_job():
        job.status = 'running'
        job.save()
        
        try:
            events = scrape_linkedin_events(
                keyword=keyword,
                platform=platform,
                start_date=data.get('start_date').isoformat() if data.get('start_date') else None,
                end_date=data.get('end_date').isoformat() if data.get('end_date') else None,
                min_duration_minutes=data.get('min_duration_minutes'),
                max_duration_minutes=data.get('max_duration_minutes'),
                filters=data.get('filters', {})
            )
            
            job.status = 'completed'
            job.results = events
            job.completed_at = datetime.now()
            job.save()
            
        except Exception as e:
            job.status = 'failed'
            job.error_message = str(e)
            job.completed_at = datetime.now()
            job.save()
    
    # Start thread
    thread = threading.Thread(target=process_job)
    thread.daemon = True
    thread.start()
    
    return Response({
        'status': 'accepted',
        'job_id': job_id,
        'message': 'Search job started'
    }, status=status.HTTP_202_ACCEPTED)


def get_dummy_events(platform, keywords, start_date, end_date):
    """Generate dummy events for demonstration"""
    from datetime import timedelta
    import random
    
    dummy_data = [
        {
            'id': 1,
            'name': 'Tech Innovation Summit 2024',
            'description': 'Join industry leaders discussing the latest technological innovations and future trends in AI, blockchain, and sustainable tech solutions.',
            'event_type': 'online',
            'platform': 'linkedin',
            'link': 'https://example.com/tech-summit',
            'keywords': 'tech, innovation, AI, blockchain',
        },
        {
            'id': 2,
            'name': 'Digital Marketing Conference',
            'description': 'Learn cutting-edge digital marketing strategies from top professionals. Network with marketing experts and discover new tools.',
            'event_type': 'onsite',
            'platform': 'facebook',
            'link': 'https://example.com/marketing-conf',
            'keywords': 'marketing, digital, strategy, networking',
        },
        {
            'id': 3,
            'name': 'Startup Pitch Competition',
            'description': 'Watch emerging startups pitch their innovative ideas to investors. Interactive Q&A sessions and networking opportunities included.',
            'event_type': 'online',
            'platform': 'twitter',
            'link': 'https://example.com/pitch-comp',
            'keywords': 'startup, pitch, investment, networking',
        },
        {
            'id': 4,
            'name': 'Creative Photography Workshop',
            'description': 'Learn advanced photography techniques, editing tips, and creative composition from professional photographers. Share your work and get feedback.',
            'event_type': 'online',
            'platform': 'instagram',
            'link': 'https://example.com/photo-workshop',
            'keywords': 'photography, creative, workshop, editing',
        },
    ]
    
    # Filter dummy data based on platform and add dates
    filtered_events = []
    for event in dummy_data:
        if event['platform'] == platform:
            # Add random dates within the search range
            event_start = start_date + timedelta(days=random.randint(0, 7))
            event_end = event_start + timedelta(hours=random.randint(2, 8))
            
            event.update({
                'start_date': event_start.isoformat(),
                'end_date': event_end.isoformat(),
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
            })
            filtered_events.append(event)
    
    return filtered_events
