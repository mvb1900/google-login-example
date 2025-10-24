# views.py
import requests
import secrets
import json
from django.shortcuts import redirect
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.models import User
from urllib.parse import urlencode
import logging

logger = logging.getLogger(__name__)

@csrf_exempt
def google_callback(request):

    # 1. Lấy code từ URL
    code = request.GET.get('code')
    if not code:
        return redirect(f'{settings.FRONTEND_URL}?error=missing_code')
    
    try:
        # 2. Đổi code lấy TOKENS từ Google
        token_data = {
            'client_id': settings.GOOGLE_CLIENT_ID,
            'client_secret': settings.GOOGLE_CLIENT_SECRET,
            'redirect_uri': settings.GOOGLE_REDIRECT_URI,
            'grant_type': 'authorization_code',
            'code': code,
        }
        
        token_response = requests.post(
            'https://oauth2.googleapis.com/token',
            data=token_data
        )
        token_response.raise_for_status()
        google_tokens = token_response.json()
        
        # 3. Lấy user info
        user_response = requests.get(
            'https://www.googleapis.com/oauth2/v2/userinfo',
            headers={'Authorization': f'Bearer {google_tokens["access_token"]}'}
        )
        user_response.raise_for_status()
        user_info = user_response.json()
        
        # 4. Tạo hoặc lấy User
        user, created = User.objects.get_or_create(
            username=user_info['email'],
            defaults={
                'email': user_info['email'],
                'first_name': user_info.get('given_name', ''),
                'last_name': user_info.get('family_name', ''),
            }
        )
        
        # 5. Login user
        login(request, user)
        
        # 6. TẠO JWT TOKEN CHO FRONTEND (Backend token)
        # Tạo random token thay vì JWT phức tạp
        backend_token = secrets.token_urlsafe(32)
        
        # 7. Lưu token vào Session (cho API sau này)
        request.session['user_token'] = backend_token
        request.session['google_tokens'] = google_tokens
        
        # 8. Params ĐẦY ĐỦ cho Frontend
        frontend_params = {
            # User info
            'success': 'true',
            'user_id': user.id,
            'email': user.email,
            'name': f"{user.first_name} {user.last_name}".strip(),
            'avatar': user_info.get('picture', ''),
            'new_user': 'true' if created else 'false',
            
            # GOOGLE TOKENS (Frontend có thể dùng)
            'google_access_token': google_tokens['access_token'],
            'google_refresh_token': google_tokens.get('refresh_token', ''),
            'google_token_expires': google_tokens['expires_in'],
            'google_scope': google_tokens.get('scope', ''),
            # BACKEND TOKEN (cho API calls)
            'backend_token': backend_token,
        }
        
        # 9. REDIRECT về Frontend
        redirect_url = f"{settings.FRONTEND_URL}?{urlencode(frontend_params)}"
        return redirect(redirect_url)
        
    except Exception as e:
        logger.error(f"Google OAuth error: {e}")
        error_params = {'error': 'login_failed', 'message': str(e)}
        return redirect(f"{settings.FRONTEND_URL}?{urlencode(error_params)}")