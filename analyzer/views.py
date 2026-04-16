from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.conf import settings

from .services.spotify_client import get_spotify_oauth, get_spotify_client
from .services.analysis import get_user_playlists, analyze_playlist
from .services.report import generate_report
from .models import AnalysisResult


def index(request):
    return redirect('login')


def login_view(request):
    oauth = get_spotify_oauth(request)
    auth_url = oauth.get_authorize_url()
    return redirect(auth_url)


def callback_view(request):
    code = request.GET.get('code')
    error = request.GET.get('error')

    if error or not code:
        return redirect('login')

    oauth = get_spotify_oauth(request)
    token_info = oauth.get_access_token(code, as_dict=True)
    request.session['spotify_token_info'] = token_info

    return redirect('analyze')


def analyze_view(request):
    sp = get_spotify_client(request)
    if not sp:
        return redirect('login')

    if request.method == 'POST':
        playlist_id = request.POST.get('playlist_id')
        if not playlist_id:
            return redirect('analyze')

        features = analyze_playlist(sp, playlist_id)
        if not features:
            return render(request, 'analyzer/analyze.html', {
                'playlists': get_user_playlists(sp),
                'error': '이 플레이리스트는 분석할 수 있는 트랙이 없습니다.',
            })

        report_text = generate_report(features)

        result = AnalysisResult.objects.create(
            playlist_id=playlist_id,
            playlist_name=features['playlist_name'],
            playlist_cover_url=features.get('playlist_cover_url', ''),
            report_text=report_text,
            valence=features['valence'],
            energy=features['energy'],
            danceability=features['danceability'],
            tempo=features['tempo'],
            acousticness=features['acousticness'],
        )

        return redirect('result', share_id=result.share_id)

    playlists = get_user_playlists(sp)
    return render(request, 'analyzer/analyze.html', {'playlists': playlists})


def result_view(request, share_id):
    result = get_object_or_404(AnalysisResult, share_id=share_id)
    tempo_normalized = round(min(result.tempo / 250, 1.0), 3)

    context = {
        'result': result,
        'tempo_normalized': tempo_normalized,
        'share_url': request.build_absolute_uri(),
    }
    return render(request, 'analyzer/result.html', context)


def logout_view(request):
    request.session.flush()
    return redirect('login')
