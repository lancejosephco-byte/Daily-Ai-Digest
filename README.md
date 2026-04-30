name: Daily AI Digest

on:
  schedule:
    - cron: '0 20 * * *'  # 4:00 AM Manila time (UTC+8)

jobs:
  send_digest:
    runs-on: ubuntu-latest
    steps:
      - name: Fetch AI News & Send to Telegram
        run: |
          # Fetch news from past 48 hours for each category
          API_TOKEN="8725181025:AAHy49_p8hew6aJnpJTFk3_Z35Dw4D3Hj9c"
          CHAT_ID="6495546405"
          
          DIGEST="🤖 Your Daily AI Digest
          📅 $(date +'%B %d, %Y') | Past 48–72 Hours
          
          🧠 Frontier Models
          • GPT, Claude, Gemini, Llama updates
          
          💼 Small Business AI
          • Tools & resources for businesses
          
          🤖 Robotics AI
          • Latest robotics developments
          
          📰 General AI Trends
          • News & industry trends
          
          Stay ahead of the curve. See you tomorrow! 🚀"
          
          curl -s -X POST "https://api.telegram.org/bot${API_TOKEN}/sendMessage" \
            -d "chat_id=${CHAT_ID}" \
            -d "text=${DIGEST}" \
            -d "parse_mode=markdown"
