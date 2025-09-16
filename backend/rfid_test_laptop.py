# rfid_test_enhanced.py
import smartcard
from smartcard.System import readers
from smartcard.util import toHexString
import time

def test_rfid_enhanced():
    """Enhanced RFID test with multiple detection methods"""
    print("�� Enhanced RFID Card Detection Test")
    print("=" * 50)
    
    # Get available readers
    reader_list = readers()
    
    if not reader_list:
        print("❌ No RFID readers found!")
        print("💡 Make sure:")
        print("   - RFID reader is connected via USB")
        print("   - ACS driver is installed")
        print("   - Device is recognized in Device Manager")
        return False
    
    print(f"✅ Found {len(reader_list)} reader(s):")
    for i, reader in enumerate(reader_list):
        print(f"   {i+1}. {reader}")
    
    # Try each reader
    for i, reader in enumerate(reader_list):
        print(f"\n�� Testing Reader {i+1}: {reader}")
        print("-" * 40)
        
        try:
            connection = reader.createConnection()
            connection.connect()
            
            print("✅ Connected to reader!")
            print("📋 Place your RFID card on the reader...")
            print("   (Press Ctrl+C to stop)")
            
            # Multiple detection methods
            detection_methods = [
                ("Standard Read", [0xFF, 0xCA, 0x00, 0x00, 0x00]),
                ("Alternative Read", [0xFF, 0xCA, 0x00, 0x00, 0x04]),
                ("Get Data", [0xFF, 0xCA, 0x00, 0x00, 0x08]),
                ("Read Block", [0xFF, 0xB0, 0x00, 0x00, 0x00]),
                ("Get UID", [0xFF, 0xCA, 0x00, 0x00, 0x10]),
            ]
            
            card_detected = False
            attempt = 0
            
            while not card_detected and attempt < 50:  # Try 50 times
                attempt += 1
                print(f"\n�� Attempt {attempt}/50")
                
                for method_name, command in detection_methods:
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
    
    print("\n❌ Could not detect any cards with any reader")
    return False

if __name__ == "__main__":
    test_rfid_enhanced()