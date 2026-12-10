
from rembg import remove, new_session
from PIL import Image, ImageDraw
import io

input_image = Image.open("school_photo.jpg").convert("RGB")

session = new_session("u2net")

raw_result = remove(input_image, session=session)
raw_student = Image.open(io.BytesIO(raw_result)).convert("RGBA")

clean_result = remove(
    input_image,
    session=session,
    alpha_matting=True,
    alpha_matting_foreground_threshold=240,
    alpha_matting_background_threshold=10,
    alpha_matting_erode_size=10
)

student = Image.open(io.BytesIO(clean_result)).convert("RGBA")

card = Image.new("RGBA", (600, 800), (30, 100, 200, 255))

draw = ImageDraw.Draw(card)
draw.rounded_rectangle((20, 20, 580, 780), radius=25, outline="white", width=5)
draw.text((220, 40), "STUDENT ID", fill="white")

student.thumbnail((500, 650))

x = (600 - student.width) // 2
y = 110

card.alpha_composite(student, (x, y))

card.convert("RGB").save("blue_id_card.jpg")

raw_matte = raw_student.getchannel("A")
raw_matte.save("raw_matte.png")

ghost_background = Image.new("RGBA", (600, 800), (30, 100, 200, 255))

raw_student.thumbnail((500, 650))
ghost_background.alpha_composite(raw_student, (x, y))

ghost_background.convert("RGB").save("raw_matte_ghost.jpg")

display(input_image)
display(raw_matte)
display(card.convert("RGB"))
display(ghost_background.convert("RGB"))
