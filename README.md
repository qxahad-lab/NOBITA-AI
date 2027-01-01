# NOBITA AI — Free Telegram Bot

NOBITA is a Telegram AI assistant designed to run on the **Cloudflare Workers Free plan** with **Cloudflare Workers AI's free daily allocation**. No OpenAI API key, Render paid worker, or paid subscription is required for this setup.

## Free deployment

1. Create a free account at https://dash.cloudflare.com/ and open **Workers & Pages**.
2. Install Node.js on a computer, then clone this repository:
   ```bash
   git clone https://github.com/qxahad-lab/NOBITA-AI.git
   cd NOBITA-AI
   npm install
   npx wrangler login
   ```
3. In this repository folder, add the two encrypted Worker secrets:
   ```bash
   npx wrangler secret put TELEGRAM_BOT_TOKEN
   npx wrangler secret put TELEGRAM_WEBHOOK_SECRET
   ```
   Use the Telegram bot token from @BotFather. For the webhook secret, use a random 32–64 character string containing letters and numbers. Never publish either secret.
4. Deploy:
   ```bash
   npx wrangler deploy
   ```
5. Wrangler prints a URL like `https://nobita-ai.<your-subdomain>.workers.dev`. Open this URL followed by `/setup?key=YOUR_TELEGRAM_WEBHOOK_SECRET` once in your browser. The page should return `{"ok":true}`.
6. Open your Telegram bot and send `/start`.

## Free-plan limits

- Cloudflare Workers Free: up to 100,000 requests/day.
- Cloudflare Workers AI: 10,000 Neurons/day free allocation.
- When a free quota is exhausted, requests may stop until the quota resets. Do not upgrade to a paid plan if the requirement is strictly zero cost.

## Commands

- `/start` — start the bot
- `/help` — show help
- `/about` — about NOBITA
- `/reset` — start a fresh chat (this initial free webhook version does not retain chat history)
- `/status` — check the worker

## Notes

This Cloudflare version uses Telegram webhooks and the Workers AI binding. It does not need an OpenAI API key. The first free version handles text messages; persistent memory, voice, image understanding, proactive alerts, and other advanced features are not yet implemented in this Worker.
