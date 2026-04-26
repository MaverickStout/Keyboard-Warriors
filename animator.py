from PIL import Image
from PIL import ImageOps

class Animator:
    def __init__(self, scale=2):
        self.idle_frames = self.load_strip("sprites/idle.png", frame_width=46, frame_height=55)
        self.walk_frames = self.load_sheet("sprites/walk.png", cols=4, rows=6)
        self.run_frames = self.load_sheet("sprites/run.png", cols=4, rows=5)
        self.jump_frames = self.load_sheet("sprites/jump.png", cols=4, rows=6)
        self.dodge_frames = self.load_sheet("sprites/back dodge(fx included).png", cols=4, rows=6)

        self.idle_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.idle_frames
        ]

        self.walk_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.walk_frames
        ]

        self.run_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.run_frames
        ]

        self.jump_frames = [
            f.crop(f.getbbox())
            for f in self.jump_frames
        ]

        self.jump_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.jump_frames
        ]

        self.dodge_frames = [
            f.resize((f.width * scale, f.height * scale), Image.NEAREST)
            for f in self.dodge_frames
        ]
        
        self.dodge_frames = [
            f.crop(f.getbbox())
            for f in self.dodge_frames
        ]

        self.dodge_frames = [
            ImageOps.expand(f, border=10, fill=(0,0,0,0))
            # left, top, right, bottom
            for f in self.dodge_frames           
        ]
        print(f"dodge frame size: {self.dodge_frames[0].size}")

        def find_content_bounds(frame):
            bbox = frame.getbbox()
            return bbox

        print(f"run frame 0 bounds: {find_content_bounds(self.run_frames[0])}")
        print(f"jump frame 0 bounds: {find_content_bounds(self.jump_frames[0])}")
        print(f"dodge frame 0 bounds: {find_content_bounds(self.dodge_frames[0])}")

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
# sanity check   
if __name__ == "__main__":
    a = Animator()
    print(f"idle frames: {len(a.idle_frames)}")
    print(f"walk frames: {len(a.walk_frames)}")
    print(f"run frames: {len(a.run_frames)}")
    print(f"jump frames: {len(a.jump_frames)}")
    print(f"dodge frames: {len(a.dodge_frames)}")