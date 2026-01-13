import os
from flask import Flask, render_template, jsonify, request, send_from_directory
from bot import trading_bot, config, bot_logger

# Configure Flask to serve React build
# Paths are relative to this file (ui/app.py)
# ../frontend/dist
current_dir = os.path.dirname(os.path.abspath(__file__))
dist_dir = os.path.join(os.path.dirname(current_dir), 'frontend', 'dist')
assets_dir = os.path.join(dist_dir, 'assets')

app = Flask(__name__, 
            static_folder=assets_dir,
            static_url_path='/assets',
            template_folder=dist_dir)


@app.route('/')
def index():
    """Render main dashboard"""
    return render_template('index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve other static files from dist"""
    return send_from_directory(dist_dir, filename)


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current bot status"""
    try:
        status = trading_bot.get_status()
        return jsonify({
            "success": True,
            "data": status
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/start', methods=['POST'])
def start_bot():
    """Start the trading bot"""
    try:
        success = trading_bot.start()
        return jsonify({
            "success": success,
            "message": "Bot started" if success else "Failed to start bot"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/stop', methods=['POST'])
def stop_bot():
    """Stop the trading bot"""
    try:
        success = trading_bot.stop()
        return jsonify({
            "success": success,
            "message": "Bot stopped" if success else "Failed to stop bot"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/pause', methods=['POST'])
def pause_bot():
    """Pause the trading bot"""
    try:
        trading_bot.pause()
        return jsonify({
            "success": True,
            "message": "Bot paused"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/resume', methods=['POST'])
def resume_bot():
    """Resume the trading bot"""
    try:
        trading_bot.resume()
        return jsonify({
            "success": True,
            "message": "Bot resumed"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/emergency-stop', methods=['POST'])
def emergency_stop():
    """Emergency stop - close all positions and stop"""
    try:
        trading_bot.emergency_stop()
        return jsonify({
            "success": True,
            "message": "Emergency stop executed"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/demo', methods=['POST'])
def run_demo():
    """Generate demo data"""
    try:
        trading_bot.generate_demo_data()
        return jsonify({
            "success": True,
            "message": "Demo data generated"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/config', methods=['GET', 'POST'])
def handle_config():
    """Get or update configuration"""
    if request.method == 'GET':
        try:
            params = config.get_all_dynamic()
            return jsonify({
                "success": True,
                "data": params
            })
        except Exception as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            # Convert string values to appropriate types
            updates = {}
            if 'ENTRY_PRICE' in data:
                updates['ENTRY_PRICE'] = float(data['ENTRY_PRICE'])
            if 'EXIT_PRICE' in data:
                updates['EXIT_PRICE'] = float(data['EXIT_PRICE'])
            if 'STOP_LOSS_PRICE' in data:
                updates['STOP_LOSS_PRICE'] = float(data['STOP_LOSS_PRICE'])
            if 'MAX_BET' in data:
                updates['MAX_BET'] = float(data['MAX_BET'])
            if 'MAX_DAILY_LOSS' in data:
                updates['MAX_DAILY_LOSS'] = float(data['MAX_DAILY_LOSS'])
            if 'SIDE' in data:
                updates['SIDE'] = data['SIDE']
            if 'PAPER_MODE' in data:
                updates['PAPER_MODE'] = data['PAPER_MODE']
            
            config.update(updates)
            bot_logger.info(f"Configuration updated: {updates}")
            
            return jsonify({
                "success": True,
                "message": "Configuration updated"
            })
        except ValueError as e:
            return jsonify({
                "success": False,
                "error": f"Validation error: {str(e)}"
            }), 400
        except Exception as e:
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500


@app.route('/api/trades', methods=['GET'])
def get_trades():
    """Get trade history"""
    try:
        return jsonify({
            "success": True,
            "data": trading_bot.get_trades()
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/market', methods=['POST'])
def update_market():
    """Update market ID (only if bot is stopped)"""
    if trading_bot.is_running:
        return jsonify({
            "success": False,
            "error": "Bot must be stopped to change market"
        }), 400
        
    try:
        data = request.json
        if "market_id" in data:
            success = config.update({"MARKET_ID": data["market_id"]})
            return jsonify({"success": success})
        else:
            return jsonify({"success": False, "error": "Missing market_id"}), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get price history for chart"""
    try:
        return jsonify({
            "success": True,
            "data": trading_bot.get_history()
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get recent log entries"""
    try:
        count = request.args.get('count', default=20, type=int)
        logs = bot_logger.get_recent_logs(count)
        return jsonify({
            "success": True,
            "data": logs
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


if __name__ == '__main__':
    port = config.FLASK_PORT
    print(f"""
    ╔════════════════════════════════════════╗
    ║   Polymarket Trading Bot - Control     ║
    ║            Panel Started               ║
    ╚════════════════════════════════════════╝
    
    🌐 Dashboard: http://localhost:{port}
    
    ⚠️  Make sure you have configured .env file!
    
    Press Ctrl+C to stop the server
    """)
    
    app.run(host='0.0.0.0', port=port, debug=False)
