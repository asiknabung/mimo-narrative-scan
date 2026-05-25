# 🚀 Narrative Trade Signal Generator

> Detect emerging narratives from social media and generate trading signals with confidence scores.

Built for the **Xiaomi MiMo 100T** program — Project 5/5.

---

## Step 1: Install

```bash
git clone https://github.com/your-username/mimo-narrative-scan.git
cd mimo-narrative-scan
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Step 2: Configure

Copy the environment template and add your API keys:

```bash
cp .env.example .env
# Edit .env with your keys
```

Tune detection sensitivity in `config/signal_rules.yaml`:

```yaml
signal_generation:
  buy_threshold: 0.7    # Confidence >= 0.7 → BUY
  sell_threshold: 0.3   # Confidence <= 0.3 → SELL
```

## Step 3: Run Your First Scan

```bash
python main.py scan
```

**Expected output:**

```
🔍 Narrative Trade Signal Scanner

Found 1 narrative(s):

  📢 moon — 4 mentions, velocity 16.0/hr
     Keywords: moon, crypto
     Sentiment: +0.80

📈 Trade Signals:

🚨 Narrative Trade Alerts
┌────────┬───────────┬────────────┬─────────────────────────┐
│ Signal │ Narrative │ Confidence │ Reason                  │
├────────┼───────────┼────────────┼─────────────────────────┤
│ BUY    │ moon      │ 78.32%     │ High sentiment (0.80)…  │
└────────┴───────────┴────────────┴─────────────────────────┘
```

## Step 4: Set Up Telegram Alerts

1. Create a bot via [@BotFather](https://t.me/BotFather) and copy the token
2. Set `TELEGRAM_BOT_TOKEN` in your `.env`
3. Run the bot:

```bash
python main.py bot
```

**Bot commands:**

| Command    | Description                        |
|------------|------------------------------------|
| `/scan`    | Run narrative detection + signals  |
| `/signals` | Get current trade signals          |
| `/status`  | Check system health                |
| `/help`    | Show help message                  |

## Step 5: Backtest Strategies

```bash
python main.py backtest
```

**Expected output:**

```
📊 Backtest Results
┌──────────────────┬─────────┐
│ Metric           │   Value │
├──────────────────┼─────────┤
│ total_return     │  0.0125 │
│ buy_hold_return  │  0.0175 │
│ alpha            │ -0.0050 │
│ num_signals      │  3      │
│ num_trades       │  1      │
└──────────────────┴─────────┘
```

## Architecture

```
Social Posts → NarrativeDetector (TF-IDF clustering)
                    ↓
              TrendAnalyzer (momentum + moving averages)
                    ↓
             SignalGenerator (confidence scoring)
                    ↓
              AlertSystem (rate-limited alerts)
                    ↓
            Telegram Bot / CLI display
```

## Run Tests

```bash
python -m pytest tests/ -v
```

---

## FAQ

**Q: How does narrative detection work?**
A: Posts are vectorized with TF-IDF and clustered using Agglomerative Clustering. Each cluster becomes a "narrative" with keywords, sentiment, and velocity metrics.

**Q: What determines the confidence score?**
A: Confidence combines sentiment (35%), trend momentum (30%), mention velocity (20%), and trend strength (15%). Volume spikes add a 1.2x multiplier.

**Q: Can I add live Twitter data?**
A: Set `TWITTER_BEARER_TOKEN` in `.env` and modify the data source in `main.py` to use `tweepy.Client` for live streaming.

**Q: How do I avoid alert spam?**
A: The `alerts` section in `signal_rules.yaml` has cooldown (30 min per narrative) and rate limits (10/hour).

---

*Built with MiMo — Xiaomi's reasoning model series.*
