# Self-hosted Postiz for The Debt of War: setup guide

Total time is about 45–60 minutes, done once. Everything below uses free tiers.
You never give Claude your Google or YouTube password; you sign in yourself on your own server.

## 1. Get a free server: Oracle Cloud "Always Free"
Postiz needs at least 2 CPUs and 4 GB of RAM (it runs a database, a queue, Elasticsearch and Temporal).
1. Sign up at https://www.oracle.com/cloud/free/. A card is asked for to verify you, but Always Free resources are not charged.
2. Go to Compute, then Instances, then Create instance.
   - Image: **Ubuntu 24.04** (or 22.04).
   - Shape: **Ampere VM.Standard.A1.Flex**, 2 OCPU, 12 GB RAM. This is inside the Always Free limit.
   - Under "Add SSH keys", choose "Generate a key pair" and download the private key.
   - If it says "out of capacity", try another availability domain or try again later.
3. Open ports 80 and 443: go to the instance's subnet, then Security List, then Add Ingress Rules. Source `0.0.0.0/0`, TCP, destination ports `80,443`.
4. Note the instance's **public IP address**.

## 2. Get a free web address: DuckDNS
1. Sign in at https://www.duckdns.org.
2. Create a subdomain such as `debtofwar-post`, which gives you `debtofwar-post.duckdns.org`.
3. Put your server's public IP in the "current ip" box and click "update ip".

## 3. Create the Google sign-in app (free)
1. Go to https://console.cloud.google.com and create a project called "Postiz".
2. Go to APIs & Services, then Library. Enable **YouTube Data API v3**, **YouTube Analytics API** and **YouTube Reporting API**.
3. Go to APIs & Services, then OAuth consent screen. Choose **External**, fill in the app name and your email, and under **Test users** add the Google account that owns the channel.
4. Go to APIs & Services, then Credentials. Choose Create credentials, then **OAuth client ID**, with type **Web application**.
   - Authorized redirect URI: `https://debtofwar-post.duckdns.org/integrations/social/youtube` (use your own subdomain).
5. Copy the **Client ID** and **Client secret**. They go only on your server in step 4, not in chat.

## 4. Install Postiz on the server
In Oracle's web console, open **Cloud Shell**, or use any SSH app, and connect: `ssh -i yourkey.key ubuntu@YOUR_IP`. Then run:

```bash
sudo -i
git clone -b claude/gallant-dirac-jq6cbc https://github.com/odomchukwuebukaelens-png/Bukky-1 /opt/bukky
DOMAIN=debtofwar-post.duckdns.org YOUTUBE_CLIENT_ID=paste-id YOUTUBE_CLIENT_SECRET=paste-secret bash /opt/bukky/tools/postiz/setup.sh
```
(If the repository is private, upload the `tools/postiz` folder to the server instead and run `setup.sh` from it.)

Wait 3–5 minutes, then open `https://debtofwar-post.duckdns.org`. You should see the Postiz sign-up page with a padlock.

## 5. In Postiz
1. Create your account. Then lock sign-ups with the command that `setup.sh` printed.
2. Click **Add channel**, choose **YouTube**, and sign in with the channel's Google account. Google will warn that the app is unverified; click "Continue", which is normal for your own test app.
3. Go to **Settings**, then **Developers**, and leave the page open. Tell Claude "Postiz is ready" and give your address (for example `debtofwar-post.duckdns.org`). Claude will then open a secure form where you paste the API key. The key is stored by the cloud environment, never in chat or in files.

## How Claude schedules a video
```bash
POSTIZ_URL=https://debtofwar-post.duckdns.org tools/postiz/postiz_youtube.sh channels
POSTIZ_URL=https://debtofwar-post.duckdns.org tools/postiz/postiz_youtube.sh schedule video.mp4 "Title" description.txt 2026-12-20T15:00:00.000Z public thumbnail.jpg "tag1,tag2"
```
Claude will show you the title, time and visibility before each schedule call.
