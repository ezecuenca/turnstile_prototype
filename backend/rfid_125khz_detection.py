# rfid_125khz_detection.py
import smartcard
from smartcard.System import readers
from smartcard.util import toHexString
import time

def detect_125khz_card():
    """Detect 125kHz RFID card using correct protocol"""
    print("🔍 125kHz RFID Card Detection")
    print("=" * 40)
    
    reader_list = readers()
    
    if not reader_list:
        print("❌ No RFID readers found!")
        return False
    
    print(f"✅ Found {len(reader_list)} reader(s):")
    for i, reader in enumerate(reader_list):
        print(f"   {i+1}. {reader}")
    
    # Try each reader
    for i, reader in enumerate(reader_list):
        print(f"\n Testing Reader {i+1}: {reader}")
        
        try:
            connection = reader.createConnection()
            connection.connect()
            
            print("✅ Connected to reader!")
            print("📋 Place your 125kHz RFID card on the reader...")
            print("   (Press Ctrl+C to stop)")
            
            # 125kHz specific detection methods
            methods = [
                ("EM4100 Read", [0xFF, 0xCA, 0x00, 0x00, 0x00]),
                ("Get ATR", [0xFF, 0xCA, 0x00, 0x00, 0x04]),
                ("Read UID", [0xFF, 0xCA, 0x00, 0x00, 0x08]),
                ("Get Data", [0xFF, 0xCA, 0x00, 0x00, 0x10]),
                ("Alternative Read", [0xFF, 0xB0, 0x00, 0x00, 0x00]),
            ]
            
            card_detected = False
            attempt = 0
            
            while not card_detected and attempt < 30:
                attempt += 1
                print(f"\n Attempt {attempt}/30")
                
                for method_name, command in methods:
                    try:
                        print(f"   Testing: {method_name}")
                        response, sw1, sw2 = connection.transmit(command)
                        
                        print(f"   Response: {toHexString(response)}")
                        print(f"   Status: {sw1:02X} {sw2:02X}")
                        
                        if sw1 == 0x90 and sw2 == 0x00:  # Success
                            card_id = toHexString(response)
                            print(f"🎉 CARD DETECTED!")
                            print(f"   Method: {method_name}")
                            print(f"   Card ID: {card_id}")
                            print(f"   Raw bytes: {response}")
                            card_detected = True
                            break
                        elif sw1 == 0x63 and sw2 == 0x00:
                            print(f"   Card present but no data")
                        elif sw1 == 0x6A and sw2 == 0x82:
                            print(f"   File not found")
                        elif sw1 == 0x6A and sw2 == 0x86:
                            print(f"   Wrong parameters")
                        else:
                            print(f"   Status: {sw1:02X} {sw2:02X}")
                        
                        time.sleep(0.1)
                        
                    except Exception as e:
                        print(f"   Error: {e}")
                        time.sleep(0.1)
                
                if not card_detected:
                    print("⏳ No card detected, waiting...")
                    time.sleep(0.5)
            
            if card_detected:
                print(f"\n✅ SUCCESS! Card detected with Reader {i+1}")
                return True
            else:
                print(f"\n❌ No card detected with Reader {i+1}")
                connection.disconnect()
                
        except Exception as e:
            print(f"❌ Error with Reader {i+1}: {e}")
            continue
    
    print("\n❌ Could not detect any cards")
    return False

if __name__ == "__main__":
    detect_125khz_card()