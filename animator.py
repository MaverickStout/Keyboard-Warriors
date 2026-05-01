import json
import os
from PIL import Image, ImageOps

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Animator:
    def __init__(self, character_path, scale_override=None):
        self.character_path = character_path
        config_path = os.path.join(character_path, "config.json")

        with open(config_path, "r") as f:
            self.config = json.load(f)

        self.scale = scale_override if scale_override is not None else self.config["scale"]
        self.frames = {} # all animations stored by slot name
        self.offsets = self.config["offsets"]

        # load all sprites defined in config
        for slot, data in self.config["sprites"].items():
            # build full path to sprite file
            sprite_path = os.path.join(self.character_path, "sprites", data["file"])
            # check data["type"] call strip or sheet accordingly
            if data["type"] == "strip":
                loaded = self.load_strip(sprite_path, cols=data["cols"], rows=data["rows"])
            else:
                loaded = self.load_sheet(sprite_path, cols=data["cols"], rows=data["rows"])
            # run normalize_frames on the result
            loaded = self.normalize_frames(loaded)
            # resize by scale
            loaded = [
                f.resize((f.width * self.scale, f.height * self.scale), Image.NEAREST)
                for f in loaded
            ]
            # store in self.frames[slot]
            self.frames[slot] = loaded

    def load_strip(self, path, cols, rows):
        img_target = Image.open(path)
        frame_list = []
        frame_width = img_target.width // cols
        frame_height = img_target.height // rows
        for i in range(cols):
            left = i * frame_width
            right = left + frame_width
            frame_list.append(img_target.crop((left, 0, right, frame_height)))
        return frame_list



    def load_sheet(self, path, cols, rows):
        # load the image

        img_target = Image.open(path)
        frame_list = []

        frame_width  = img_target.width // cols
        frame_height = img_target.height // rows

        # loop through rows, then columns
        for r in range(rows):
            for c in range(cols):
                # crop each cell and append to a list
                top = r * frame_height
                left = c * frame_width
                bottom = top + frame_height
                right = left + frame_width
                # return the list
                frame_list.append(img_target.crop((left, top, right, bottom)))
        
        return frame_list
    
    def normalize_frames(self, frames):
        # filter empty frames
        frames = [f for f in frames if f.getbbox() is not None]
        # find consistent bounding box across all frames
        all_boxes = [f.getbbox() for f in frames]
        left = min(b[0] for b in all_boxes)
        top = min(b[1] for b in all_boxes)
        right = max(b[2] for b in all_boxes)
        bottom = max(b[3] for b in all_boxes)
        # crop all frames to same box
        return [f.crop((left, top, right, bottom)) for f in frames]
    
# sanity check   
if __name__ == "__main__":
    characters = ["zero2", "knight", "knight2", "samurai"]
    for char in characters:
        print(f"\n--- {char} ---")
        a = Animator(os.path.join(BASE_DIR, f"characters/{char}"))
        for slot, frames in a.frames.items():
            print(f"{slot}: {len(frames)} frames")