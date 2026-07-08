import csv
import spotipy
from spotipy.oauth2 import SpotifyPKCE

import time # for sleep
import types
from typing import Optional

import signal # for graceful shutdown
import sys
from tqdm import tqdm # for Loading bar

# LOGIN PERFORMED HERE
# ENTER YOUR CREDENTIALS INSIDE config.py
from config import CLIENT_ID, REDIRECT_URI

sp = spotipy.Spotify(auth_manager=SpotifyPKCE(
    client_id=CLIENT_ID,
    redirect_uri=REDIRECT_URI,
    scope="user-library-read playlist-read-private playlist-read-collaborative"
))
# Handles CTRL+C
def handle_interrupt(sig: int, frame: types.FrameType) :
    print("\nscraper stopped mid-progress. Bye bye....( ╥﹏╥) ノシ")
    sys.exit(0)

# Loads metadata of all tracks in a playlist into an array for use
# api_results should be paginated response from sp.<call>
def load_songs(api_results: dict) -> list:
    track_list = []
    num_tracks = api_results['total']
    print(f"Loading... found {num_tracks} songs")

    # begin loading: we add first 20 songs, then continue checking for more pages
    # with is just fancy loading bar progress display with tqdm lib
    with tqdm(total = num_tracks) as progress:
        track_list.extend(api_results['items'])
        progress.update(len(api_results['items']))
        while api_results['next']:
            time.sleep(0.1)
            api_results = sp.next(api_results) # will throw exception if it fails
            track_list.extend(api_results['items'])
            progress.update(len(api_results['items']))

    return track_list


# Converts a single song into a csv row info
def convert_track_to_csv(item: dict) -> Optional[list[str]]:
    track = item.get('track')
    # Added at is the date and time of when added
    added_at = item.get("added_at", "")

    # Empty track
    if track is None:
        return None

    # Podcast
    if track.get("type") != "track":
        return None

    # Local tracks are written with placeholder info.
    if track.get('is_local'):
        return [
            track.get('name', 'unknown'),
            'local file',
            'local file',
            added_at
        ]

    name = track.get("name")
    artists = track.get("artists") or []
    album = track.get("album") or {}

    if not name:
        return None

    artist_names = [artist.get("name", "unknown artist") for artist in artists]
    album_name = album.get("name", "unknown album")

    return [
        name,
        ", ".join(artist_names) if artist_names else "unknown artist",
        album_name,
        added_at
    ]

# converts a single playlist into a standalone csv file with metadata
def convert_csv(playlist_name: str, track_list: list) -> None:
    # sanitize playlist name for file formatting
    safe_name = playlist_name.replace('/', '_').replace(':', '_')
    try:
        with open(f"playlist-csv/{safe_name}.csv", 'w', newline="") as playlist_f:
            writer = csv.writer(playlist_f)
            writer.writerow(['title', 'artist', 'album', 'added_at'])
            for item in track_list:
                row = convert_track_to_csv(item)

                if row is None:
                    continue

                writer.writerow(row)
    except IOError as e:
        print(f"failed to open file: {e}")

# Scrapes the entire liked songs library for this user
def scrape_liked():
    # Load liked songs into a single array for processing
    liked_tracks = load_songs(sp.current_user_saved_tracks())

    with open('liked_songs.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['title', 'artist', 'album', 'added_at'])

        # then write into csv for each individual song
        for item in liked_tracks:
            track = item['track']
            writer.writerow([
                track['name'],
                ', '.join([artist['name'] for artist in track['artists']]),
                track['album']['name'],
                item['added_at']
            ])

            # STDOUT feedback msg
            print(f"Wrote into csv: "
              f"SONG: {track['name']}, "
              f"MAIN ARTIST: {track['artists'][0]['name']}"
              f"ALBUM: {track['album']['name']}"
              f"LIKED DATE: {item['added_at']}")

    # Reaching here means completion
    print(f"~~~ Done! {len(liked_tracks)} songs from (LIKED SONGS) written. ~~~")

# Scrapes all playlists for a user and converts each individually to a csv file
def scrape_playlists():
    print("beginning playlist scraping...")

    # Searching for playlists
    playlists = []
    api_playlist_result = sp.current_user_playlists()

    # Add into playlists list first 20, then continue search
    playlists.extend(api_playlist_result['items'])
    page_num = 1
    while api_playlist_result['next']:
        page_num += 1
        print(f"Found page [{page_num}]")
        api_playlist_result = sp.next(api_playlist_result)
        playlists.extend(api_playlist_result['items'])

    # Then write as individual csv for each playlist
    for playlist in playlists:
        print(f"fetching: {playlist['name']}")
        # Do not fetch unowned playlists
        if playlist['owner']['id'] != sp.current_user()['id']:
            print(f"skipping [{playlist['name']}]: not your playlist")
            continue

        # fetch actual tracks for this playlist first
        track_list = load_songs(sp.playlist_items(playlist['id'], additional_types=('track',)))
        # Writing a single csv here
        convert_csv(playlist['name'], track_list)
        print(f"done processing: {playlist['name']}")

    print("Done! ~~~ All playlists processed ~~~")

def main():
    signal.signal(signal.SIGINT, handle_interrupt)
    print("☆*:・ﾟ scraper running... ☆*:・ﾟ\n")
    time.sleep(0.5)
    receiving_input = True

    option: int = -1
    while receiving_input:
        print("Select a function:"
              "\nbackup liked songs [1]"
              "\nbackup all playlists [2]"
              "\nbackup everything [3]"
              "\nExit program [0]")

        try:
            option = int(input("╰( ͡° ͜ʖ ͡° )つ──☆*:・ﾟ: "))
        except ValueError:
            print("That's not a number...")
            time.sleep(1)
            continue

        if option > 3 or option < 0:
            print("Invalid option selected, try again")
            time.sleep(1)
            continue
        else:
            receiving_input = False

    if option == 0:
        sys.exit(0)
    elif option == 1:
        scrape_liked()
    elif option == 2:
        scrape_playlists()
    else:
        scrape_liked()
        scrape_playlists()

    print("Finished, exiting program...")
    return

if __name__ == "__main__":
    main()