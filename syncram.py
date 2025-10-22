'''


      ,gg,                                                                                
     i8""8i                                                                               
     `8,,8'                                                                               
      `88'                                                                                
      dP"8,                                                                               
     dP' `8a  gg     gg   ,ggg,,ggg,     ,gggg,   ,gggggg,    ,gggg,gg   ,ggg,,ggg,,ggg,  
    dP'   `Yb I8     8I  ,8" "8P" "8,   dP"  "Yb  dP""""8I   dP"  "Y8I  ,8" "8P" "8P" "8, 
_ ,dP'     I8 I8,   ,8I  I8   8I   8I  i8'       ,8'    8I  i8'    ,8I  I8   8I   8I   8I 
"888,,____,dP,d8b, ,d8I ,dP   8I   Yb,,d8,_    _,dP     Y8,,d8,   ,d8b,,dP   8I   8I   Yb,
a8P"Y88888P" P""Y88P"8888P'   8I   `Y8P""Y8888PP8P      `Y8P"Y8888P"`Y88P'   8I   8I   `Y8
                   ,d8I'                                                                  
                 ,dP'8I                                                                   
                ,8"  8I                                                                   
                I8   8I                                                                   
                `8, ,8I                                                                   
                 `Y8P"                                                                    

Made with ❤ by codydafoxie, October 21st/22nd 2025.

Dedicated to my amazing friends from the Polish furry fandom. 

"Daj tuli"
- The author himself
'''

# Importing telethon (Telegram API)
from telethon import TelegramClient, events
from telethon.tl.functions.account import SaveMusicRequest
from telethon.tl.types import InputDocument

# Pylast, asyncio, tagging, logging, toml support.
import pylast, asyncio, taglib, logging, toml

# We will need path for checking if the config exists. I'll leave it off to you to guess what exit does!
from os import path
from sys import exit

# I will have to keep them defined here
last_saved_song = None 
last_sent_msg = None

# Syncram configuration tool. This function is mostly self-explainatory.
def createConfiguration():
    print("Welcome to the Syncram configuration tool.")
    print()
    print("The setup has detected the lack of a configuration file (config.toml)")
    print("A configuration file must be created.")
    print()
    print("Do you wish to proceed (y/n)")

    while True:
        confirm = input(">")
        if confirm.lower() == "y":
            break
        elif confirm.lower() == "n":
            exit()
        else:
            print("Invalid value")
            print(confirm)

    print()
    print("[TELEGRAM]")

    while True:
        telegram_API_ID = input("Enter your Telegram API ID: ")
        if telegram_API_ID:
            if telegram_API_ID.isdigit():
                break
            else:
                print("The Telegram API ID must be a number!")
                print("(TIP) Check README.md for instructions on how to obtain the API ID.")
        else:
            print("(TIP) Check README.md for instructions on how to obtain the API ID.")
    
    while True:
        telegram_API_hash = input("Enter your Telegram API hash: ")
        if telegram_API_hash:
            break
        else:
            print("(TIP) Check README.md for instructions on how to obtain the API hash.")
    
    print()
    print("[LASTFM]")

    while True:
        lastfm_API_key = input("Enter your LastFM API key: ")
        if lastfm_API_key:
            break
        else:
            print("(TIP) Check README.md for instructions on how to obtain the API key.")
    
    while True:
        lastfm_API_secret = input("Enter your LastFM API secret: ")
        if lastfm_API_secret:
            break
        else:
            print("(TIP) Check README.md for instructions on how to obtain the API secret.")

    while True:
        lastfm_username = input("Enter your LastFM username: ")
        if lastfm_username:
            break

    print()
    print("You're all set up! Would you like to perform advanced configuration too? (y/n)")
    while True:
        confirm = input(">")
        if confirm.lower() == "y":
            print("Would you like to enable debug mode? (y/n)")
            while True:
                confirm = input(">")
                if confirm.lower() == "y":
                    debugbool = "true" # TOML bools need to be lowercase
                    break
                elif confirm.lower() == "n":
                    debugbool = "false"
                    break
                else:
                    print("Invalid value")
            
            while True:
                cooldown = input("Enter get_now_playing checking cooldown (default: 0): ")
                if not cooldown:
                    cooldown = 0
                    break
                else:
                    if cooldown.isdigit():
                        break
                    else:
                        print("The cooldown must be a number!")
            break
        elif confirm.lower() == "n":
            # Set defaults
            debugbool = "false"
            cooldown = 0
            break
        else:
            print("Invalid value")

    # The config "skeleton"
    config = f'''
    [telegram]
    api_id = "{telegram_API_ID}"
    api_hash = "{telegram_API_hash}"

    [lastfm]
    api_key = "{lastfm_API_key}"
    api_secret = "{lastfm_API_secret}"
    username = "{lastfm_username}"

    [config]
    debug = {debugbool}
    cooldown = {cooldown}
    ''' # More configuration options soon?

    # Parse the config with TOML
    parsedConfig = toml.loads(config)

    # Write the config to a file
    with open('config.toml', 'w') as f:
        toml.dump(parsedConfig, f)

# Monitor LastFM
async def monitorLastFM():
    global last_saved_song, last_sent_msg

    # None for now.
    playing_track = None

    # Main loop
    while True:
        try:
            # Get current track using the LastFM API.
            new_track = await asyncio.to_thread(user.get_now_playing)
            
            # If track is different than the current playing one, take action.
            if new_track != playing_track:
                # Clean up the previous track
                if last_saved_song is not None:
                    try:
                        await client(SaveMusicRequest(id=last_saved_song, unsave=True)) # 1) Remove the previous audio from the profile
                        logger.debug("Un-saved previous song.")
                    except Exception as e:
                        logger.warning(f"Failed to un-save last song: {e!r}")
                    last_saved_song = None # Reset the variable
                if last_sent_msg is not None:
                    try:
                        await client.delete_messages('me', last_sent_msg.id) # 2) Delete the message in Saved Messages.
                        logger.debug("Deleted previous sent song.")
                    except Exception as e:
                        logger.warning(f"Failed to delete previous song: {e!r}")
                    last_sent_msg = None
                playing_track = new_track
                with taglib.File("placeholder.mp3", save_on_exit=True) as track: # Open the placeholder with taglib. TODO: Add custom placeholder filename support in config. For now it can be changed by replacing the placeholder.mp3 file or editing the code itself.
                    logger.debug(f"Opened tagger. Current tags: {track.tags}") # Is probably empty or contains tags from the previous song.
                    track.tags["ARTIST"] = [str(playing_track.artist)] # Apply new artist tags.
                    track.tags["TITLE"] = [str(playing_track.title)] # Apply new title tags.
                    logger.debug(f"Closing tagger. New tags: {track.tags}") # Should contain new tags
                msg = await client.send_file('me', "placeholder.mp3") # Send the file to Saved Messages (to yourself)
                last_sent_msg = msg # Useful so it can be cleaned up

                await addToProfile(events.NewMessage.Event(msg))  # Add audio to profile: see below.
            await asyncio.sleep(config["config"]["cooldown"]) # Cooldown (default: 0)
        except Exception as e: # Something went wrong.
            # When pausing a track, the function can return:
            # root - ERROR - monitorLastFM failed: AttributeError("'NoneType' object has no attribute 'artist'")
            # This has no real consequences but TODO: fix this?

            logger.error(f"monitorLastFM failed: {repr(e)}")

# Add audio to profile
async def addToProfile(event):
    global last_saved_song # Keep the last saved song so it can be cleaned up later.
    doc = event.message.media.document # A quick shortcut to the attachment of the message (the audio file)
    if event.is_private and event.chat_id == (await client.get_me()).id and event.message.audio != None and any(
        getattr(attr, "voice", False) == False
        and attr.__class__.__name__ == "DocumentAttributeAudio"
        for attr in doc.attributes): # If the message is in Saved Messages, if it is an audio and is NOT a voice message.
        logger.debug("Adding audio to profile...")

        # Create an InputDocument out of the message
        song = InputDocument(id=doc.id,
                             access_hash=doc.access_hash,
                             file_reference=doc.file_reference
                             )
        # Add audio to profile
        try:
            result = await client(SaveMusicRequest(
                id=song,
                unsave = False 
            )) # Add audio to profile using SaveMusicRequest
            if result:
                logger.debug(f"Added {getattr(doc.attributes[0], 'title', 'Unknown title')}")
                last_saved_song = song
            else:
                logger.error("SaveMusicRequest failed.")
        except Exception as e:
            print(f"SaveMusicRequest threw an exception: {e}")
        
async def main():
    # Start Telegram API
    await client.start()
    logger.debug("Telethon client started.")

    # Run the main loop.
    asyncio.create_task(monitorLastFM())

    # Keep the client running.
    await client.run_until_disconnected()

if __name__ == "__main__":

    # Check for configuration
    if not path.isfile('config.toml'):
        createConfiguration() # The file doesn't exist, run the configuration tool.

    # Now that we are sure the configuration exists, open the configuration.
    with open('config.toml', 'r') as f:
        config = toml.load(f) # Load the configuration into a dictionary

    # Create and configure logger

    # If the debug flag is set to true logging will be enabled to a file, because of libraries generating a huge amount of DEBUG logs.
    # Otherwise, all logs except for the debug ones will be displayed to the console.
    if config["config"]["debug"]: # If the value is True or basically anything (a string, a number). 
                                  # The configuration tool should not allow you to do that, but you can modify the config yourself. TODO: do something with it? 
        logging.basicConfig(filename="syncram.log", # Log into a file. WARNING: WSError can leave your API key and API secret in your logs. That's not safe.
                        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', # Example: 
                        filemode='w')                                                  # 2025-10-22 17:06:04,892 - root - ERROR - monitorLastFM failed: AttributeError("'NoneType' object has no attribute 'artist'")           
    else: # If the value is Empty or False
        logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    logger = logging.getLogger() # Get the logger

    if config["config"]["debug"]:
        logger.setLevel(logging.DEBUG) # Set the level to DEBUG
    else:
        logger.setLevel(logging.WARNING) # Set the level to WARNING

    # Credentials
    # Taken from the config file.

    # Telegram
    telegram = {
        "api_id": config["telegram"]["api_id"],
        "api_hash": config["telegram"]["api_hash"],
        "session_name": "Syncram Session"
    }

    try:
        client = TelegramClient(telegram["session_name"], telegram["api_id"], telegram["api_hash"], app_version="v1.0") # Log in to telegram. If no .session file is present, you will be asked to enter your phone number and verify.
    except Exception as e:
        logger.critical(f"Failed to get access to Telegram API: {e}")
        exit(1)

    try:  
        network = pylast.LastFMNetwork(
            api_key=config["lastfm"]["api_key"],
            api_secret=config["lastfm"]["api_secret"],
        ) # Use the LastFM API
    except Exception as e:
        logger.critical(f"Failed to get access to LastFM API: {e}")
        exit(1)

    user = network.get_user(config["lastfm"]["username"]) # Get your username. If you wanted to, you can set the username value to your friend's LastFM username...
                                                          # ...why would you want that though?

    asyncio.run(main()) # Run the main function. It is needed.



# Free hugs to everyone who read all of that.