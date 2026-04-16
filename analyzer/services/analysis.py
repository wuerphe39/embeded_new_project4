def get_user_playlists(sp):
    """로그인 유저의 플레이리스트 목록 반환"""
    playlists = []
    results = sp.current_user_playlists(limit=50)

    while results:
        for item in results['items']:
            if item is None:
                continue
            cover_url = ''
            if item.get('images'):
                cover_url = item['images'][0]['url']
            playlists.append({
                'id': item['id'],
                'name': item['name'],
                'track_count': item['tracks']['total'],
                'cover_url': cover_url,
            })
        results = sp.next(results) if results.get('next') else None

    return playlists


def get_track_ids(sp, playlist_id):
    """플레이리스트의 모든 트랙 ID 수집"""
    track_ids = []
    results = sp.playlist_tracks(playlist_id, fields='items(track(id)),next')

    while results:
        for item in results['items']:
            track = item.get('track')
            if track and track.get('id'):
                track_ids.append(track['id'])
        results = sp.next(results) if results.get('next') else None

    return track_ids


def get_audio_features(sp, track_ids):
    """트랙 ID 리스트로 Audio Features 조회 (100개 배치 처리)"""
    features = []
    for i in range(0, len(track_ids), 100):
        batch = track_ids[i:i + 100]
        result = sp.audio_features(batch)
        if result:
            features.extend([f for f in result if f is not None])
    return features


def analyze_playlist(sp, playlist_id):
    """플레이리스트 Audio Features 평균값 딕셔너리 반환"""
    track_ids = get_track_ids(sp, playlist_id)

    if not track_ids:
        return None

    features_list = get_audio_features(sp, track_ids)

    if not features_list:
        return None

    keys = ['valence', 'energy', 'danceability', 'tempo', 'acousticness']
    averages = {key: sum(f[key] for f in features_list) / len(features_list) for key in keys}
    averages['track_count'] = len(features_list)

    playlist_info = sp.playlist(playlist_id, fields='name,images')
    averages['playlist_name'] = playlist_info.get('name', '')
    cover = playlist_info.get('images', [])
    averages['playlist_cover_url'] = cover[0]['url'] if cover else ''

    return averages
