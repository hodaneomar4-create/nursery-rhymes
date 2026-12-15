# Daily nursery rhyme videos

Every day, a GitHub Actions job makes a sing-along video (bouncing-ball lyrics,
synthesized melody) from a traditional, public-domain rhyme and uploads it to
YouTube marked **Made for Kids**. Runs at 7:40am US Eastern (8:40am in summer).

- `rhymes.py`: lyrics and melodies. Add more rhymes here.
- `make_video.py`: renders the video. `daily.py`: picks today's rhyme and uploads.
- Test locally without uploading: `DRY_RUN=1 python daily.py`

## One-time YouTube setup

1. Go to https://console.cloud.google.com, create a project, and enable
   **YouTube Data API v3** (APIs & Services → Library).
2. **OAuth consent screen**: User type *External*, fill in the app name and your
   email, add the scope `.../auth/youtube.upload`, then click **Publish app**
   (status *In production*). In *Testing* status the refresh token stops working
   after 7 days. Google will show an "unverified app" warning when you sign in;
   that's expected for a personal tool.
3. **Credentials → Create credentials → OAuth client ID → Desktop app**.
   Download the JSON file.
4. On your own computer, sign in with the Google account that owns the channel:
   ```
   pip install google-auth-oauthlib
   python get_token.py path/to/client_secret.json
   ```
5. In this GitHub repo: Settings → Secrets and variables → Actions → add the
   secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
6. Actions tab → *Daily nursery rhyme* → **Run workflow** to test.

## Important: videos start private until Google audits your API project

YouTube locks every video uploaded through a new, unaudited API project to
**private**. To post publicly, submit the YouTube API Services audit form:
https://support.google.com/youtube/contact/yt_api_form (choose the
compliance audit / quota extension option). Until it's approved, either flip
each video to public in YouTube Studio, or set a repository *variable*
`YT_PRIVACY` = `private` so the intent is explicit.

## Content notes

- 8 rhymes rotate. Every time through, the colour theme, key, tempo,
  instrument and title style change. Still, YouTube's monetization policy
  penalises mass-produced, repetitive content, so add new rhymes to
  `rhymes.py` over time.
- Videos are flagged Made for Kids (required by COPPA): comments, notifications
  and personalized ads are turned off for them.
