# ⚡ Quick Start

## Start Everything with One Command

```bash
cd /Users/andrewweeks/repos/builder_agent
./run.sh
```

That's it! Your browser will open automatically to http://localhost:5173

## Stop Everything

```bash
./stop.sh
```

## What Happens When You Run `./run.sh`

1. ✅ Checks if Docker is running
2. ✅ Starts PostgreSQL (if needed)
3. ✅ Starts Ollama (if needed)
4. ✅ Starts backend server (port 8000)
5. ✅ Starts frontend server (port 5173)
6. ✅ Opens browser automatically
7. ✅ Shows you service status and logs

## Using the App

1. **Select an Agent**: Click "Llama 3 Assistant" in the sidebar
2. **Start Chatting**: Click "+ New Chat" button
3. **Send Messages**: Type and press Enter
4. **Watch Magic**: See AI responses stream in real-time!

## Troubleshooting

If something goes wrong:

```bash
# View backend logs
tail -f /tmp/backend.log

# View frontend logs
tail -f /tmp/frontend.log

# Check if services are running
lsof -i :8000  # Backend
lsof -i :5173  # Frontend
lsof -i :5432  # PostgreSQL
```

## Next Steps

- 📚 Read `README.md` for full documentation
- 🔧 Visit http://localhost:8000/docs for API docs
- 🎨 Check `SETUP_COMPLETE.md` for advanced features

---

**Happy Chatting!** 🎉



