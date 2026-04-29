from PIL import Image
from PIL import ImageOps

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Animator:
    def __init__(self, scale=2):
        self.idle_frames = self.load_strip(os.path.join(BASE_DIR, "sprites/idle.png"), frame_width=46, frame_height=55)
        self.walk_frames = self.load_sheet(os.path.join(BASE_DIR, "sprites/walk.png"), cols=4, rows=6)
        self.run_frames = self.load_sheet(os.path.join(BASE_DIR, "sprites/run.png"), cols=4, rows=5)
        self.jump_frames = self.load_sheet(os.path.join(BASE_DIR, "sprites/jump.png"), cols=4, rows=6)
        self.dodge_frames = self.load_sheet(os.path.join(BASE_DIR, "sprites/back dodge(fx included).png"), cols=4, rows=6)
        self.atk_frames = self.load_sheet(os.path.join(BASE_DIR, "sprites/1x atk_merged.png"), cols=4, rows=5)
        self.healing_frames = self.load_sheet(os.path.join(BASE_DIR, "sprites/healing_merged.png"), cols=3, rows=6)
        self.crouching_frames = self.load_sheet(os.path.join(BASE_DIR, "sprites/crouching.png"), cols=3, rows=5)
        self.slide_frames = self.load_sheet(os.path.join(BASE_DIR, "sprites/slide_merged.png"), cols=3, rows=6)
        self.hurt_frames = self.load_sheet(os.path.join(BASE_DIR, "sprites/hard hit.png"), cols=6, rows=6)
        self.idle_frames = self.normalize_frames(self.idle_frames)

        self.idle_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.idle_frames
        ]

        self.walk_frames = self.normalize_frames(self.walk_frames)

        self.walk_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.walk_frames
        ]

        self.run_frames = self.normalize_frames(self.run_frames)

        self.run_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.run_frames
        ]

        self.jump_frames = self.normalize_frames(self.jump_frames)

        self.jump_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.jump_frames
        ]

        self.dodge_frames = self.normalize_frames(self.dodge_frames)

        self.dodge_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.dodge_frames
        ]

        self.atk_frames = self.normalize_frames(self.atk_frames)

        self.atk_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.atk_frames
        ]

        self.healing_frames = self.normalize_frames(self.healing_frames)

        self.healing_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.healing_frames
        ]

        self.crouching_frames = self.normalize_frames(self.crouching_frames)

        self.crouching_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.crouching_frames
        ]

        self.slide_frames = self.normalize_frames(self.slide_frames)

        self.slide_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.slide_frames
        ]

        self.hurt_frames = self.normalize_frames(self.hurt_frames)

        self.hurt_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.hurt_frames
        ]

        # Test Prints
        print(f"dodge frame size: {self.dodge_frames[0].size}")

        def find_content_bounds(frame):
            bbox = frame.getbbox()
            return bbox

        print(f"run frame 0 bounds: {find_content_bounds(self.run_frames[0])}")
        print(f"jump frame 0 bounds: {find_content_bounds(self.jump_frames[0])}")
        print(f"dodge frame 0 bounds: {find_content_bounds(self.dodge_frames[0])}")
        print(f"healing frame 0 bounds: {find_content_bounds(self.healing_frames[0])}")
        print(f"crouching frame 0 bounds: {find_content_bounds(self.crouching_frames[0])}")
        print(f"hurt frame 0 bounds: {find_content_bounds(self.hurt_frames[0])}")
        print(f"run frame 0 size: {self.run_frames[0].size}")
        print(f"atk frame 0 size: {self.atk_frames[0].size}")
        print(f"jump frame 0 size: {self.jump_frames[0].size}")
        print(f"dodge frame 0 size: {self.dodge_frames[0].size}")
        print(f"healing frame 0 size: {self.healing_frames[0].size}")
        print(f"crouching frame 0 size: {self.crouching_frames[0].size}")
        print(f"slide frames 0 size: {self.slide_frames[0].size}")
        print(f"hurt frames 0 size: {self.hurt_frames[0].size}")

    def load_strip(self, path, frame_width, frame_height):
        # load the image, then loop across it horizontally
        # crop out each frame and append to a list)
        # return the list

        img_target = Image.open(path)
        frame_list = []

        total_frames = img_target.width // frame_width

        for i in range(total_frames):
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
    a = Animator()
    print(f"idle frames: {len(a.idle_frames)}")
    print(f"walk frames: {len(a.walk_frames)}")
    print(f"run frames: {len(a.run_frames)}")
    print(f"jump frames: {len(a.jump_frames)}")
    print(f"dodge frames: {len(a.dodge_frames)}")
    print(f"atk frames: {len(a.atk_frames)}")
    print(f"healing frames: {len(a.healing_frames)}")
    print(f"crouching frames: {len(a.crouching_frames)}")
    print(f"slide frames: {len(a.slide_frames)}")
    print(f"hurt frames: {len(a.hurt_frames)}")