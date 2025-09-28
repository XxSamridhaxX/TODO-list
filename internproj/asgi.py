"""
ASGI config for internproj project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application
import webapp.routing
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'internproj.settings')

application = ProtocolTypeRouter(
    {
        'https': get_asgi_application(),
        'websocket': AuthMiddlewareStack(
            URLRouter(
                webapp.routing.websocket_urlpatterns
            )
        ),
    }
)
