# rfid_reader_capabilities.py
import smartcard
from smartcard.System import readers
from smartcard.util import toHexString
import time

def check_reader_capabilities():
    """Check what the reader actually supports"""
    print("🔍 Checking Reader Capabilities")
    print("=" * 40)
    
    reader_list = readers()
    
    if not reader_list:
        print("❌ No RFID readers found!")
        return False
    
    print(f"✅ Found {len(reader_list)} reader(s):")
    for i, reader in enumerate(reader_list):
        print(f"   {i+1}. {reader}")
    
    # Try the SAM reader (the one that connected)
    sam_reader = None
    for reader in reader_list:
        if "SAM" in str(reader):
            sam_reader = reader
            break
    
    if not sam_reader:
        sam_reader = reader_list[0]
    
    print(f"\n Using reader: {sam_reader}")
    
    try:
        connection = sam_reader.createConnection()
        connection.connect()
        
        print("✅ Connected to reader!")
        
        # Try to get ATR
        try:
            atr = connection.getATR()
            if atr:
                print(f"✅ ATR: {toHexString(atr)}")
            else:
                print("❌ No ATR available")
        except Exception as e:
            print(f"❌ ATR error: {e}")
        
        # Try to get reader state
        try:
            state = connection.getState()
            print(f"✅ Reader state: {state}")
        except Exception as e:
            print(f"❌ State error: {e}")
        
        # Try different APDU commands
        print("\n🔍 Testing different APDU commands...")
        
        test_commands = [
            ("Get Version", [0xFF, 0x00, 0x48, 0x00, 0x00]),
            ("Get Reader Info", [0xFF, 0x00, 0x48, 0x00, 0x01]),
            ("Get Card Type", [0xFF, 0x00, 0x48, 0x00, 0x02]),
            ("Get Reader Status", [0xFF, 0x00, 0x48, 0x00, 0x03]),
            ("Get Reader Capabilities", [0xFF, 0x00, 0x48, 0x00, 0x04]),
            ("Get Reader Version", [0xFF, 0x00, 0x48, 0x00, 0x05]),
            ("Get Reader Serial", [0xFF, 0x00, 0x48, 0x00, 0x06]),
        ]
        
        for cmd_name, command in test_commands:
            try:
                response, sw1, sw2 = connection.transmit(command)
                print(f"✅ {cmd_name}: {toHexString(response)} (Status: {sw1:02X} {sw2:02X})")
            except Exception as e:
                print(f"❌ {cmd_name}: Error - {e}")
        
        # Try to get reader information
        print("\n🔍 Trying to get reader information...")
        
        info_commands = [
            ("Get Reader Type", [0xFF, 0x00, 0x48, 0x00, 0x07]),
            ("Get Reader Model", [0xFF, 0x00, 0x48, 0x00, 0x08]),
            ("Get Reader Firmware", [0xFF, 0x00, 0x48, 0x00, 0x09]),
            ("Get Reader Hardware", [0xFF, 0x00, 0x48, 0x00, 0x0A]),
        ]
        
        for cmd_name, command in info_commands:
            try:
                response, sw1, sw2 = connection.transmit(command)
                print(f"✅ {cmd_name}: {toHexString(response)} (Status: {sw1:02X} {sw2:02X})")
            except Exception as e:
                print(f"❌ {cmd_name}: Error - {e}")
        
        connection.disconnect()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    check_reader_capabilities()