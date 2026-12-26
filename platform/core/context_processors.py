from django.conf import settings

def features(request):
    """
    Context processor to inject feature flags into all templates.
    """
    return {
        'FEATURE_SERVICEDESK_ENABLED': getattr(settings, 'FEATURE_SERVICEDESK_ENABLED', False),
        'PORTAL_HELP_ENABLED': getattr(settings, 'PORTAL_HELP_ENABLED', True),
        'PORTAL_KNOWLEDGE_CONCEPTS_ENABLED': getattr(settings, 'PORTAL_KNOWLEDGE_CONCEPTS_ENABLED', True),
        'PORTAL_PROFILE_ENABLED': getattr(settings, 'PORTAL_PROFILE_ENABLED', True),
        'PORTAL_PROFILE_EDIT_ENABLED': getattr(settings, 'PORTAL_PROFILE_EDIT_ENABLED', False),
        'PORTAL_PROFILE_PASSWORD_CHANGE_ENABLED': getattr(settings, 'PORTAL_PROFILE_PASSWORD_CHANGE_ENABLED', True),
    }
