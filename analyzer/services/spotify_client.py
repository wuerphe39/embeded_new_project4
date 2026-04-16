import spotipy
from spotipy.oauth2 import SpotifyOAuth
from spotipy.cache_handler import CacheHandler
from django.conf import settings


SCOPE = 'playlist-read-private user-top-read'


class DjangoSessionCacheHandler(CacheHandler):
    """세션별로 토큰을 저장하는 커스텀 캐시 핸들러 — 다중 유저 충돌 방지"""

    def __init__(self, request):
        self.request = request

    def get_cached_token(self):
        return self.request.session.get('spotify_token_info')

    def save_token_to_cache(self, token_info):
        self.request.session['spotify_token_info'] = token_info
        self.request.session.modified = True


def get_spotify_oauth(request):
    return SpotifyOAuth(
        client_id=settings.SPOTIFY_CLIENT_ID,
        client_secret=settings.SPOTIFY_CLIENT_SECRET,
        redirect_uri=settings.SPOTIFY_REDIRECT_URI,
        scope=SCOPE,
        cache_handler=DjangoSessionCacheHandler(request),
        show_dialog=True,
    )


def get_spotify_client(request):
    """세션 토큰으로 Spotipy 클라이언트 반환. 만료 시 자동 갱신."""
    oauth = get_spotify_oauth(request)
    token_info = oauth.get_cached_token()

    if not token_info:
        return None

    if oauth.is_token_expired(token_info):
        token_info = oauth.refresh_access_token(token_info['refresh_token'])

    return spotipy.Spotify(auth=token_info['access_token'])
