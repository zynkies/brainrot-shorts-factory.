# Brainrot Shorts Factory (free-tier prototype)

An iPhone-manageable GitHub Actions project that generates one original vertical cartoon Short per run, creates local Piper narration, renders the video with FFmpeg, and optionally uploads it to YouTube.

## What this actually does

- Uses Gemini API when `GEMINI_API_KEY` is configured.
- Falls back to a built-in original sample story if Gemini is unavailable.
- Creates original, programmatically drawn glossy cartoon characters and backgrounds with Pillow. These are stylized 2D illustrations with pseudo-3D shading and camera movement, **not generated 3D models or AI video footage**.
- Generates speech using the open-source Piper TTS voice model.
- Creates captions and assembles a 720x1280 MP4.
- Uploads only if all three YouTube secrets are configured.
- Otherwise saves the MP4 and story as a GitHub Actions artifact.

This repository does not promise unlimited AI generation. Gemini free-tier availability, rate limits, GitHub runner limits, YouTube quota, OAuth verification and platform policies can change.

## iPhone setup

1. Sign in to GitHub in Safari and create a **public** repository named `brainrot-shorts-factory`.
2. Upload all files from this project, preserving the `.github/workflows/produce.yml` folder path.
3. Open the repository's **Actions** tab and enable workflows.
4. Open **Produce YouTube Short** and tap **Run workflow**.
5. Wait for the job to finish. Open its run and download the `brainrot-short-N` artifact. The MP4 is inside `output/short.mp4`.

The daily schedule is 17:00 UTC. GitHub scheduled workflows can be delayed. You can change the cron expression in `.github/workflows/produce.yml`.

## Optional Gemini story generation

1. Have an eligible account owner review Google's current age and API terms.
2. Visit https://aistudio.google.com/app/apikey and create an API key if eligible for the free tier.
3. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Add a secret named `GEMINI_API_KEY`.
5. The workflow uses `gemini-2.5-flash` by default. If that model is unavailable to your account, change `GEMINI_MODEL` in the workflow to a model currently listed for your API key.

Do not put API keys in source files, issues, commits, or screenshots. Free-tier access and quotas are not guaranteed. If the key is absent or generation fails, the factory uses its built-in fallback story.

## Optional YouTube upload setup

**Age and account note:** Google Cloud and YouTube developer features have age and account eligibility requirements. Because the channel owner is under 18, a parent or guardian should review the current requirements and manage any developer account and payment/monetization arrangements where required. Do not misstate the account holder or age.

1. A parent/guardian or otherwise eligible account owner creates a Google Cloud project at https://console.cloud.google.com/.
2. Enable **YouTube Data API v3** for the project.
3. Configure the OAuth consent screen. Use the current Google instructions for the account type and testing/publishing status.
4. Create an OAuth client of type **Desktop app** or another client type permitted by Google's current instructions.
5. One supported setup route is Google's OAuth 2.0 Playground. If using your own OAuth client, configure the redirect URI required by the Playground (`https://developers.google.com/oauthplayground`) in the Google Cloud OAuth client, then enter your client ID and secret in the Playground settings. Request this scope:
   `https://www.googleapis.com/auth/youtube.upload`
   Authorize the channel-owning account and exchange the authorization code for tokens. Copy the refresh token directly into the GitHub secret; never paste it into chat or a repository file. Follow Google's current OAuth instructions if the Playground flow changes.
6. Add these repository Actions secrets:
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`
7. Run the workflow manually and inspect the logs. Never print or commit the secrets.

### Important YouTube OAuth and upload notes

- Current YouTube Data API documentation says uploads from unverified API projects are **not automatically restricted to private visibility**. The workflow nevertheless defaults to `private` as a safe first-test setting. See https://developers.google.com/youtube/data/guides/quota_and_compliance_audits.
- Google OAuth projects left in **Testing** can issue refresh tokens that expire after seven days. That means unattended uploads may stop after a week unless the eligible account owner configures an appropriate production consent status and meets Google's applicable verification requirements. See https://support.google.com/cloud/answer/15549945.
- YouTube upload quota, OAuth policies and API terms still apply.
- Automatic upload is not the same as guaranteed public distribution or monetization.

To test safely, leave `YOUTUBE_PRIVACY: private`. After the owner has reviewed the channel and confirmed the consent setup is appropriate, they can deliberately change the workflow value to `unlisted` or `public`. Do not misrepresent the channel's audience setting.

## Security

- Never store secrets in this public repository.
- Store keys only in **Settings → Secrets and variables → Actions**.
- Use a dedicated Google Cloud project and revoke credentials if exposed.
- Do not share refresh tokens, client secrets, or API keys in chat or screenshots.
- Public repository source code is visible to everyone. Secrets are not exposed to workflow code unless explicitly passed as environment variables.

## Free-tier caveats

- GitHub Actions public-repository standard runners are generally free, but GitHub policies and usage limits apply.
- Gemini API free quota depends on current eligibility, model, region, and usage limits.
- Piper downloads a free voice model from Hugging Face at runtime; availability and license terms for the selected voice model should be checked.
- GitHub artifacts are temporary and expire after seven days in this workflow.
- This is a prototype, not a guaranteed commercial production service.

## Local run (optional)

Requires Python 3.11, FFmpeg, Piper, and network access for the voice model. Then:

```bash
pip install -r requirements.txt
python main.py
```

## Files

- `main.py` — pipeline entry point
- `story_generator.py` — Gemini story generation and fallback
- `voice_generator.py` — Piper narration
- `video_renderer.py` — cartoon scene rendering, captions and FFmpeg assembly
- `youtube_upload.py` — optional YouTube Data API upload
- `.github/workflows/produce.yml` — scheduled/manual cloud workflow
