const MODEL = "@cf/google/gemma-4-26b-a4b-it";
const SYSTEM_PROMPT = "তুমি NOBITA AI, একজন সহায়ক, বন্ধুসুলভ বাংলা ও ইংরেজি AI সহকারী। ব্যবহারকারীর ভাষায় উত্তর দেবে। উত্তর পরিষ্কার, সত্যনিষ্ঠ ও সংক্ষিপ্ত রাখবে। যে কাজ করতে পারো না, তা করার দাবি করবে না।";

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json; charset=utf-8" },
  });
}

async function telegram(env, method, payload) {
  const response = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/${method}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload),
  });
  const result = await response.json();
  if (!result.ok) throw new Error(result.description || "Telegram API error");
  return result;
}

async function sendText(env, chatId, text) {
  const chunks = String(text || "উত্তর পাওয়া যায়নি।").match(/[\\s\\S]{1,4000}/g) || [];
  for (const chunk of chunks) {
    await telegram(env, "sendMessage", { chat_id: chatId, text: chunk });
  }
}

async function handleMessage(update, env) {
  const message = update.message;
  if (!message?.text || !message.chat?.id) return;

  const chatId = message.chat.id;
  const input = message.text.trim();

  if (input.startsWith("/start")) {
    await sendText(env, chatId, "🤖 স্বাগতম! আমি NOBITA AI।\\nবাংলা বা ইংরেজিতে প্রশ্ন করো।\\n\\nকমান্ড: /help");
    return;
  }
  if (input.startsWith("/help")) {
    await sendText(env, chatId, "NOBITA AI\\n/start — শুরু\\n/help — সাহায্য\\n/about — পরিচিতি\\n/reset — নতুন কথোপকথন\\n/status — অবস্থা");
    return;
  }
  if (input.startsWith("/about")) {
    await sendText(env, chatId, "NOBITA AI — তোমার বাংলা ও ইংরেজি AI সহকারী। Powered by Cloudflare Workers AI.");
    return;
  }
  if (input.startsWith("/reset")) {
    await sendText(env, chatId, "নতুন করে শুরু করো। এই সংস্করণে কথোপকথনের ইতিহাস সংরক্ষণ করা হয় না।");
    return;
  }
  if (input.startsWith("/status")) {
    await sendText(env, chatId, "🤖 NOBITA Worker সচল। AI: Cloudflare Workers AI (free quota-এর মধ্যে)।");
    return;
  }
  if (input.startsWith("/")) return;

  try {
    await telegram(env, "sendChatAction", { chat_id: chatId, action: "typing" });
    const result = await env.AI.run(MODEL, {
      messages: [
        { role: "system", content: SYSTEM_PROMPT },
        { role: "user", content: input },
      ],
      max_tokens: 700,
    });
    const answer = result?.response || result?.choices?.[0]?.message?.content || "উত্তর পাওয়া যায়নি।";
    await sendText(env, chatId, answer);
  } catch (error) {
    console.error("NOBITA AI error:", error);
    await sendText(env, chatId, "দুঃখিত, AI-তে সাময়িক সমস্যা হয়েছে। কিছুক্ষণ পর আবার চেষ্টা করো।");
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (request.method === "GET" && url.pathname === "/") {
      return json({ ok: true, name: "NOBITA AI", status: "ready" });
    }

    if (request.method === "GET" && url.pathname === "/setup") {
      const key = url.searchParams.get("key");
      if (!env.TELEGRAM_WEBHOOK_SECRET || key !== env.TELEGRAM_WEBHOOK_SECRET) {
        return new Response("Unauthorized", { status: 401 });
      }
      const webhookUrl = new URL(request.url);
      webhookUrl.pathname = "/telegram";
      webhookUrl.search = "";
      try {
        const result = await telegram(env, "setWebhook", {
          url: webhookUrl.toString(),
          secret_token: env.TELEGRAM_WEBHOOK_SECRET,
          allowed_updates: ["message"],
          drop_pending_updates: true,
        });
        return json({ ok: true, description: result.description || "Webhook set" });
      } catch (error) {
        console.error("Webhook setup failed:", error);
        return json({ ok: false, error: "Webhook setup failed. Check bot token." }, 500);
      }
    }

    if (request.method === "POST" && url.pathname === "/telegram") {
      if (request.headers.get("X-Telegram-Bot-Api-Secret-Token") !== env.TELEGRAM_WEBHOOK_SECRET) {
        return new Response("Forbidden", { status: 403 });
      }
      try {
        const update = await request.json();
        await handleMessage(update, env);
        return new Response("OK");
      } catch (error) {
        console.error("Webhook handling failed:", error);
        return new Response("Internal error", { status: 500 });
      }
    }

    return new Response("Not found", { status: 404 });
  },
};
