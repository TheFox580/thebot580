import time, os

from obswebsocket import obsws, requests  # noqa: E402

from websockets_auth import WEBSOCKET_HOST, WEBSOCKET_PASSWORD, WEBSOCKET_PORT

##########################################################
##########################################################


class OBSWebsocketsManager:
    ws = None

    def __init__(self):
        # Connect to websockets
        self.ws = obsws(WEBSOCKET_HOST, WEBSOCKET_PORT, WEBSOCKET_PASSWORD)
        self.connected: bool = False
        try:
            self.ws.connect()
            print("Connected to OBS Websockets!\n")
            self.connected = True
        except:
            print(
                "\nPANIC!!\nCOULD NOT CONNECT TO OBS!\nDouble check that you have OBS open and that your websockets server is enabled in OBS."
            )
            self.connected = False

    def disconnect(self):
        self.ws.disconnect()
        self.connected = False

    def is_connected(self) -> bool:
        return self.connected

    def stop_stream(self):
        self.ws.call(requests.StopStream())

    # Set the current scene
    def set_scene(self, new_scene: str):
        self.ws.call(requests.SetCurrentProgramScene(sceneName=new_scene))

    # Set the current scene
    def get_scene(
        self,
    ):
        self.ws.call(requests.GetCurrentProgramScene())

    # Set the visibility of any source's filters
    def set_filter_visibility(self, source_name: str, filter_name: str, filter_enabled:bool=True):
        self.ws.call(
            requests.SetSourceFilterEnabled(
                sourceName=source_name,
                filterName=filter_name,
                filterEnabled=filter_enabled,
            )
        )

    # Set the visibility of any source
    def set_source_visibility(self, scene_name: str, source_name: str, source_visible:bool=True):
        response = self.ws.call(
            requests.GetSceneItemId(sceneName=scene_name, sourceName=source_name)
        )
        myItemID = response.datain["sceneItemId"]
        self.ws.call(
            requests.SetSceneItemEnabled(
                sceneName=scene_name,
                sceneItemId=myItemID,
                sceneItemEnabled=source_visible,
            )
        )

    # Get the visibility of any source
    def get_source_visibility(self, scene_name: str, source_name: str) -> bool:
        response = self.ws.call(
            requests.GetSceneItemId(sceneName=scene_name, sourceName=source_name)
        )
        myItemID = response.datain["sceneItemId"]

        response = self.ws.call(
            requests.GetSceneItemEnabled(
                sceneName=scene_name,
                sceneItemId=myItemID,
            )
        )

        return response.datain["sceneItemEnabled"]

    # Returns the current text of a text source
    def get_text(self, source_name: str) -> str:
        return self.get_input_settings(source_name).datain["inputSettings"]["text"]

    # Sets the text of a text source
    def set_text(self, source_name: str, new_text: str):
        self.set_input_settings(source_name, {"text": new_text})

    def get_source_transform(self, scene_name: str, source_name: str):
        response = self.ws.call(
            requests.GetSceneItemId(sceneName=scene_name, sourceName=source_name)
        )
        myItemID = response.datain["sceneItemId"]
        response = self.ws.call(
            requests.GetSceneItemTransform(sceneName=scene_name, sceneItemId=myItemID)
        )
        transform = {}
        transform["positionX"] = response.datain["sceneItemTransform"]["positionX"]
        transform["positionY"] = response.datain["sceneItemTransform"]["positionY"]
        transform["scaleX"] = response.datain["sceneItemTransform"]["scaleX"]
        transform["scaleY"] = response.datain["sceneItemTransform"]["scaleY"]
        transform["rotation"] = response.datain["sceneItemTransform"]["rotation"]
        transform["sourceWidth"] = response.datain["sceneItemTransform"][
            "sourceWidth"
        ]  # original width of the source
        transform["sourceHeight"] = response.datain["sceneItemTransform"][
            "sourceHeight"
        ]  # original width of the source
        transform["width"] = response.datain["sceneItemTransform"][
            "width"
        ]  # current width of the source after scaling, not including cropping. If the source has been flipped horizontally, this number will be negative.
        transform["height"] = response.datain["sceneItemTransform"][
            "height"
        ]  # current height of the source after scaling, not including cropping. If the source has been flipped vertically, this number will be negative.
        transform["cropLeft"] = response.datain["sceneItemTransform"][
            "cropLeft"
        ]  # the amount cropped off the *original source width*. This is NOT scaled, must multiply by scaleX to get current # of cropped pixels
        transform["cropRight"] = response.datain["sceneItemTransform"][
            "cropRight"
        ]  # the amount cropped off the *original source width*. This is NOT scaled, must multiply by scaleX to get current # of cropped pixels
        transform["cropTop"] = response.datain["sceneItemTransform"][
            "cropTop"
        ]  # the amount cropped off the *original source height*. This is NOT scaled, must multiply by scaleY to get current # of cropped pixels
        transform["cropBottom"] = response.datain["sceneItemTransform"][
            "cropBottom"
        ]  # the amount cropped off the *original source height*. This is NOT scaled, must multiply by scaleY to get current # of cropped pixels
        return transform

    # The transform should be a dictionary containing any of the following keys with corresponding values
    # positionX, positionY, scaleX, scaleY, rotation, width, height, sourceWidth, sourceHeight, cropTop, cropBottom, cropLeft, cropRight
    # e.g. {"scaleX": 2, "scaleY": 2.5}
    # Note: there are other transform settings, like alignment, etc, but these feel like the main useful ones.
    # Use get_source_transform to see the full list
    def set_source_transform(self, scene_name: str, source_name: str, new_transform: dict):
        response = self.ws.call(
            requests.GetSceneItemId(sceneName=scene_name, sourceName=source_name)
        )
        myItemID = response.datain["sceneItemId"]
        self.ws.call(
            requests.SetSceneItemTransform(
                sceneName=scene_name,
                sceneItemId=myItemID,
                sceneItemTransform=new_transform,
            )
        )

    # Note: an input, like a text box, is a type of source. This will get *input-specific settings*, not the broader source settings like transform and scale
    # For a text source, this will return settings like its font, color, etc
    def get_input_settings(self, input_name: str):
        return self.ws.call(requests.GetInputSettings(inputName=input_name))

    #Sets the the settings of source_name in inputSettings to those
    def set_input_settings(self, source_name: str, inputSettings: dict):
        self.ws.call(requests.SetInputSettings(inputName=source_name, inputSettings=inputSettings))

    # Get list of all the input types
    def get_input_kind_list(self):
        return self.ws.call(requests.GetInputKindList())

    # Get list of all items in a certain scene
    def get_scene_items(self, scene_name: str):
        return self.ws.call(requests.GetSceneItemList(sceneName=scene_name))


if __name__ == "__main__":
    print("Connecting to OBS Websockets")
    obswebsockets_manager = OBSWebsocketsManager()

    """
    rotation = obswebsockets_manager.get_source_transform("Scene 2", "Chat_Image")[
        "rotation"
    ]
    print(rotation)

    for _ in range(5):
        new_transform = {"rotation": rotation + 5}
        obswebsockets_manager.set_source_transform(
            "Scene 2", "Chat_Image", new_transform
        )
        time.sleep(0.01)
        rotation = obswebsockets_manager.get_source_transform("Scene 2", "Chat_Image")[
            "rotation"
        ]
        print(rotation)

    for _ in range(5):
        new_transform = {"rotation": rotation - 5}
        obswebsockets_manager.set_source_transform(
            "Scene 2", "Chat_Image", new_transform
        )
        time.sleep(0.01)
        rotation = obswebsockets_manager.get_source_transform("Scene 2", "Chat_Image")[
            "rotation"
        ]
        print(rotation)
    """

    print(obswebsockets_manager.get_source_visibility("Cameras", "Main Camera"))
    print(obswebsockets_manager.get_source_visibility("Cameras", "Old Camera"))


    # print("Changing visibility on a source \n\n")
    # obswebsockets_manager.set_source_visibility('*** Mid Monitor', "Elgato Cam Link", False)
    # time.sleep(3)
    # obswebsockets_manager.set_source_visibility('*** Mid Monitor', "Elgato Cam Link", True)
    # time.sleep(3)

    # print("\nEnabling filter on a scene...\n")
    # time.sleep(3)
    # obswebsockets_manager.set_filter_visibility("/// TTS Characters", "Move Source - Godrick - Up", True)
    # time.sleep(3)
    # obswebsockets_manager.set_filter_visibility("/// TTS Characters", "Move Source - Godrick - Down", True)
    # time.sleep(5)

    # print("Swapping scene!")
    # obswebsockets_manager.set_scene('*** Camera (Wide)')
    # time.sleep(3)
    # print("Swapping back! \n\n")
    # obswebsockets_manager.set_scene('*** Mid Monitor')

    # print("Changing visibility on scroll filter and Audio Move filter \n\n")
    # obswebsockets_manager.set_filter_visibility("Line In", "Audio Move - Chat God", True)
    # obswebsockets_manager.set_filter_visibility("Middle Monitor", "DS3 - Scroll", True)
    # time.sleep(3)
    # obswebsockets_manager.set_filter_visibility("Line In", "Audio Move - Chat God", False)
    # obswebsockets_manager.set_filter_visibility("Middle Monitor", "DS3 - Scroll", False)

    # print("Getting a text source's current text! \n\n")
    # current_text = obswebsockets_manager.get_text("??? Challenge Title ???")
    # print(f"Here's its current text: {current_text}\n\n")

    # print("Changing a text source's text! \n\n")
    # obswebsockets_manager.set_text("??? Challenge Title ???", "Here's my new text!")
    # time.sleep(3)
    # obswebsockets_manager.set_text("??? Challenge Title ???", current_text)
    # time.sleep(1)

    # print("Getting a source's transform!")
    # transform = obswebsockets_manager.get_source_transform('*** Mid Monitor', "Middle Monitor")
    # print(f"Here's the transform: {transform}\n\n")

    # print("Setting a source's transform!")
    # new_transform = {"scaleX": 2, "scaleY": 2}
    # obswebsockets_manager.set_source_transform('*** Mid Monitor', "Middle Monitor", new_transform)
    # time.sleep(3)
    # print("Setting the transform back. \n\n")
    # obswebsockets_manager.set_source_transform('*** Mid Monitor', "Middle Monitor", transform)

    # response = obswebsockets_manager.get_input_settings("??? Challenge Title ???")
    # print(f"\nHere are the input settings:{response}\n")
    # time.sleep(2)

    # response = obswebsockets_manager.get_input_kind_list()
    # print(f"\nHere is the input kind list:{response}\n")
    # time.sleep(2)

    # response = obswebsockets_manager.get_scene_items('*** Mid Monitor')
    # print(f"\nHere is the scene's item list:{response}\n")
    # time.sleep(2)

    # time.sleep(300)

#############################################
