# main.py - Ajoutez cette ligne avec les autres imports
import MetaTrader5 as mt5 
# main.py - VERSION FINALE, CORRIGÉE ET AMÉLIORÉE
import time
import logging
from datetime import datetime, timezone

# Imports corrigés
from config import SYMBOL
from connexion import connect_to_mt5, disconnect
from strategy import generate_signal
from trader import execute_trade
from utils import setup_logging, send_telegram_alert
from position_manager import manage_positions


if __name__ == "__main__":
    setup_logging()
    logging.info("=== BOT DE TRADING XAUUSD DÉMARRÉ ===\n")
    send_telegram_alert("🚀 Bot de trading XAUUSD démarré !")

    if not connect_to_mt5():
        logging.critical("Échec connexion MT5 – Arrêt du bot")
        exit()
        
    # Check weekend
    current_day = datetime.now(timezone.utc).weekday()
    if current_day in [5, 6]:  # Samedi (5) ou Dimanche (6)
        logging.info("Marché fermé le weekend → Arrêt automatique du bot.")
        send_telegram_alert("📉 Marché fermé le weekend. Bot arrêté.")
        exit()

    if not connect_to_mt5():
        logging.critical("Échec connexion MT5 – Arrêt du bot")
        exit()
        
    try:
        while True:
            manage_positions()

            current_time = datetime.now(timezone.utc)
            signal_info = generate_signal(current_time)
            if signal_info:
                if isinstance(signal_info, tuple):
                    signal, sl, tp, analysis = signal_info  # Ajout analysis
                    execute_trade(signal, sl, tp)
                    logging.info(f"Analyse détaillée: {analysis}")
                    send_telegram_alert(f"Analyse: {analysis}")
                else:
                    execute_trade(signal_info)
            
            time.sleep(30)  # Vérification toutes les 30 secondes

    except KeyboardInterrupt:
        logging.info("=== DECONNEXION ===\n")
    finally:
        disconnect()