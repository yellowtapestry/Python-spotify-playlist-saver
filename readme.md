# Spotify Playlist Backup

This is a python script which uses your spotify API to back up your saved song library or playlists 
into JSON files containing information about each song.

- Locally run, no website needed
- Note: You will need to set up your own Spotify for Devs App. However this is easy to do, instructions below


## Usage

Before running the script:
1. Go to https://developer.spotify.com/
2. Login with your Spotify account. After you have done so, You should be able to click your profile name (top right of page) and see _Dashboard._
3. Click Create app -> name it anything you want. Mine is named "spoti-scraper"
4. View your newly created app in dashboard. We will take 3 things from here to use the script:
5. Copy your **Client ID**, **Client Secret**, and **Redirect URL** into the respective fields in .env.example. **remove .example** from the file name.
6. Make sure your client ID,  client secret and redirect URL are in quotes.
7. Done! Now just execute run.sh

```bash
bash ./run.sh
```

## Contributing

This is a super tiny script, but contributions, issues, and feature requests are welcome