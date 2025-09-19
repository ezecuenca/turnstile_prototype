# rfid_mifare_test.py
import smartcard
from smartcard.System import readers
from smartcard.util import toHexString
import time

def test_mifare_cards():
    """Test 13.56MHz Mifare Classic RFID cards"""
    print("🔍 13.56MHz Mifare Classic Card Test")
    print("=" * 50)
    
    # Get available readers
    reader_list = readers()
    
    if not reader_list:
        print("❌ No RFID readers found!")
        return False
    
    print(f"✅ Found {len(reader_list)} reader(s):")
    for i, reader in enumerate(reader_list):
        print(f"   {i+1}. {reader}")
    
    # Find the best reader (prefer SAM or PICC)
    best_reader = None
    for reader in reader_list:
        reader_name = str(reader)
        if "SAM" in reader_name or "PICC" in reader_name:
            best_reader = reader
            break
    
    if not best_reader:
        best_reader = reader_list[0]
    
    print(f"\n🎯 Using reader: {best_reader}")
    print("-" * 40)
    
    try:
        connection = best_reader.createConnection()
        connection.connect()
        
        print("✅ Connected to reader!")
        print("📋 Place your 13.56MHz RFID card on the reader...")
        print("   (Press Ctrl+C to stop)")
        
        # Mifare Classic specific commands
        mifare_commands = [
            ("Get Card UID", [0xFF, 0xCA, 0x00, 0x00, 0x00]),  # Get UID
            ("Get Data", [0xFF, 0xCA, 0x00, 0x00, 0x08]),      # Get Data
            ("Get Version", [0xFF, 0x00, 0x48, 0x00, 0x00]),   # Get Version
            ("Load Keys", [0xFF, 0x82, 0x00, 0x00, 0x06, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]),  # Load default key
        ]
        
        card_detected = False
        attempt = 0
        
        while not card_detected and attempt < 30:
            attempt += 1
            print(f"\n🔄 Attempt {attempt}/30")
            
            for command_name, command in mifare_commands:
                try:
                    print(f"   Testing: {command_name}")
                    response, sw1, sw2 = connection.transmit(command)
                    
                    print(f"   Response: {toHexString(response) if response else 'Empty'}")
                    print(f"   Status: {sw1:02X} {sw2:02X}")
                    
                    if sw1 == 0x90 and sw2 == 0x00:  # Success
                        if response and len(response) > 0:
                            print(f"🎉 CARD DETECTED!")
                            print(f"   Method: {command_name}")
                            print(f"   Card UID: {toHexString(response)}")
                            print(f"   Raw bytes: {response}")
                            
                            # Convert UID to readable format
                            if len(response) >= 4:
                                uid_hex = ''.join([f'{b:02X}' for b in response[:4]])
                                print(f"   UID (hex): {uid_hex}")
                                print(f"   UID (decimal): {int(uid_hex, 16)}")
                            
                            card_detected = True
                            break
                        else:
                            print(f"   Card present but no data")
                    elif sw1 == 0x63 and sw2 == 0x00:
                        print(f"   Card present but authentication needed")
                    elif sw1 == 0x6A and sw2 == 0x82:
                        print(f"   File not found")
                    elif sw1 == 0x6A and sw2 == 0x86:
                        print(f"   Wrong parameters")
                    elif sw1 == 0x6E and sw2 == 0x00:
                        print(f"   Class not supported")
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
            print(f"\n✅ SUCCESS! Mifare card detected and read!")
            print(f"🎯 Your card is working with the ACS ACR1281 reader!")
            return True
        else:
            print(f"\n❌ No card detected after 30 attempts")
            print(f"💡 Make sure:")
            print(f"   - Card is placed directly on the reader")
            print(f"   - Card is 13.56MHz Mifare Classic")
            print(f"   - Reader is properly connected")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_card_continuously():
    """Continuously test for cards (useful for testing multiple cards)"""
    print("🔄 Continuous Card Detection Test")
    print("=" * 50)
    print("Place cards on the reader one by one...")
    print("Press Ctrl+C to stop")
    
    try:
        while True:
            if test_mifare_cards():
                print("\n" + "="*50)
                print("✅ Card detected! Remove and place next card...")
                print("="*50)
                time.sleep(2)  # Wait for card removal
            else:
                time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Test stopped by user")

if __name__ == "__main__":
    print("Choose test mode:")
    print("1. Single card test")
    print("2. Continuous test (multiple cards)")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "2":
        test_card_continuously()
    else:
        test_mifare_cards()
