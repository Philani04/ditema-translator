# COMP304P2 Practical Assignment - Ditema tsa Dinoko Translator
from PIL import Image, ImageDraw
import os

TP253_sys_param_M = 3
TP253_submission_hour_H = 6
TP253_submission_day_D = 22
TP253_window_W = 7 + (3 % 3) * 2
TP253_tile_size = 28
TP253_labels = ["le", "ma", "se", "ru"]


def TP253_mirror_index(TP253_index, TP253_length):
    if TP253_length <= 1:
        return 0
    while TP253_index < 0 or TP253_index >= TP253_length:
        if TP253_index < 0:
            TP253_index = -TP253_index - 1
        if TP253_index >= TP253_length:
            TP253_index = 2 * TP253_length - TP253_index - 1
    return TP253_index


def TP253_load_rgb(TP253_path):
    TP253_image = Image.open(TP253_path).convert("RGB")
    TP253_width, TP253_height = TP253_image.size
    TP253_rgb = []
    for TP253_y in range(TP253_height):
        TP253_row = []
        for TP253_x in range(TP253_width):
            TP253_row.append(TP253_image.getpixel((TP253_x, TP253_y)))
        TP253_rgb.append(TP253_row)
    return TP253_rgb


def TP253_to_grayscale(TP253_rgb):
    TP253_gray = []
    for TP253_y in range(len(TP253_rgb)):
        TP253_row = []
        for TP253_x in range(len(TP253_rgb[TP253_y])):
            TP253_r, TP253_g, TP253_b = TP253_rgb[TP253_y][TP253_x]
            TP253_row.append(0.299 * TP253_r + 0.587 * TP253_g + 0.114 * TP253_b)
        TP253_gray.append(TP253_row)
    return TP253_gray


def TP253_adaptive_binarize(TP253_gray):
    TP253_height = len(TP253_gray)
    TP253_width = len(TP253_gray[0]) if TP253_height else 0
    TP253_binary = []
    TP253_radius = TP253_window_W // 2
    for TP253_y in range(TP253_height):
        TP253_row = []
        for TP253_x in range(TP253_width):
            TP253_total = 0.0
            TP253_count = 0
            for TP253_dy in range(-TP253_radius, TP253_radius + 1):
                TP253_yy = TP253_mirror_index(TP253_y + TP253_dy, TP253_height)
                for TP253_dx in range(-TP253_radius, TP253_radius + 1):
                    TP253_xx = TP253_mirror_index(TP253_x + TP253_dx, TP253_width)
                    TP253_total += TP253_gray[TP253_yy][TP253_xx]
                    TP253_count += 1
            TP253_local_mean = TP253_total / TP253_count
            TP253_threshold = TP253_local_mean - (TP253_submission_hour_H / 24.0)
            TP253_row.append(0 if TP253_gray[TP253_y][TP253_x] < TP253_threshold else 1)
        TP253_binary.append(TP253_row)
    return TP253_binary


def TP253_projection_profiles(TP253_binary):
    TP253_height = len(TP253_binary)
    TP253_width = len(TP253_binary[0]) if TP253_height else 0
    TP253_row_sums = []
    TP253_col_sums = []
    for TP253_y in range(TP253_height):
        TP253_sum = 0
        for TP253_x in range(TP253_width):
            if TP253_binary[TP253_y][TP253_x] == 0:
                TP253_sum += 1
        TP253_row_sums.append(TP253_sum)
    for TP253_x in range(TP253_width):
        TP253_sum = 0
        for TP253_y in range(TP253_height):
            if TP253_binary[TP253_y][TP253_x] == 0:
                TP253_sum += 1
        TP253_col_sums.append(TP253_sum)
    return TP253_row_sums, TP253_col_sums


def TP253_active_runs(TP253_profile, TP253_min_ink=1):
    TP253_runs = []
    TP253_start = None
    for TP253_i in range(len(TP253_profile)):
        if TP253_profile[TP253_i] >= TP253_min_ink:
            if TP253_start is None:
                TP253_start = TP253_i
        elif TP253_start is not None:
            TP253_runs.append((TP253_start, TP253_i))
            TP253_start = None
    if TP253_start is not None:
        TP253_runs.append((TP253_start, len(TP253_profile)))
    return TP253_runs


def TP253_crop_binary(TP253_binary, TP253_box):
    TP253_x1, TP253_y1, TP253_x2, TP253_y2 = TP253_box
    TP253_crop = []
    for TP253_y in range(TP253_y1, TP253_y2):
        TP253_row = []
        for TP253_x in range(TP253_x1, TP253_x2):
            TP253_row.append(TP253_binary[TP253_y][TP253_x])
        TP253_crop.append(TP253_row)
    return TP253_crop

def TP253_find_components(TP253_binary):
    TP253_height = len(TP253_binary)
    TP253_width = len(TP253_binary[0]) if TP253_height else 0
    if TP253_height == 0 or TP253_width == 0:
        return []

    TP253_row_profile, TP253_col_profile = (
        TP253_projection_profiles(TP253_binary)
    )
    TP253_col_runs = TP253_active_runs(TP253_col_profile, 1)
    TP253_boxes = []
    for TP253_x1, TP253_x2 in TP253_col_runs:
        TP253_min_y = TP253_height
        TP253_max_y = -1
        for TP253_y in range(TP253_height):
            TP253_found_ink = False
            for TP253_x in range(TP253_x1, TP253_x2):
                if TP253_binary[TP253_y][TP253_x] == 0:
                    TP253_found_ink = True
                    break
            if TP253_found_ink:
                if TP253_y < TP253_min_y:
                    TP253_min_y = TP253_y

                if TP253_y > TP253_max_y:
                    TP253_max_y = TP253_y
        if TP253_max_y >= TP253_min_y:
            TP253_boxes.append((
                TP253_x1,
                TP253_min_y,
                TP253_x2,
                TP253_max_y + 1
            ))

    return TP253_boxes
    
def TP253_flatten(TP253_grid):
    TP253_vector = []
    for TP253_row in TP253_grid:
        for TP253_value in TP253_row:
            TP253_vector.append(TP253_value)
    return TP253_vector
    



def TP253_resize_bilinear(TP253_grid, TP253_out_h=28, TP253_out_w=28):
    TP253_in_h = len(TP253_grid)
    TP253_in_w = len(TP253_grid[0]) if TP253_in_h else 0
    if TP253_in_h == 0 or TP253_in_w == 0:
        return [
            [1.0 for TP253_x in range(TP253_out_w)]
            for TP253_y in range(TP253_out_h)
        ]
    TP253_offset = TP253_submission_day_D % 3
    TP253_output = []
    for TP253_y in range(TP253_out_h):
        TP253_row = []
        TP253_src_y = (
            TP253_y * (TP253_in_h - 1)
            / max(1, TP253_out_h - 1)
        ) + TP253_offset
        TP253_src_y = max(
            0.0, min(float(TP253_in_h - 1), TP253_src_y)
        )
        TP253_y0 = int(TP253_src_y)
        TP253_y1 = min(TP253_y0 + 1, TP253_in_h - 1)
        TP253_fy = TP253_src_y - TP253_y0

        for TP253_x in range(TP253_out_w):
            TP253_src_x = (
                TP253_x * (TP253_in_w - 1)
                / max(1, TP253_out_w - 1)
            ) + TP253_offset

            TP253_src_x = max(
                0.0, min(float(TP253_in_w - 1), TP253_src_x)
            )
            TP253_x0 = int(TP253_src_x)
            TP253_x1 = min(TP253_x0 + 1, TP253_in_w - 1)
            TP253_fx = TP253_src_x - TP253_x0
            TP253_a = TP253_grid[TP253_y0][TP253_x0]
            TP253_b = TP253_grid[TP253_y0][TP253_x1]
            TP253_c = TP253_grid[TP253_y1][TP253_x0]
            TP253_d = TP253_grid[TP253_y1][TP253_x1]
            TP253_value = (
                TP253_a * (1 - TP253_fx) * (1 - TP253_fy)
                + TP253_b * TP253_fx * (1 - TP253_fy)
                + TP253_c * (1 - TP253_fx) * TP253_fy
                + TP253_d * TP253_fx * TP253_fy
            )
            TP253_row.append(TP253_value)
        TP253_output.append(TP253_row)

    return TP253_output


def TP253_split_vertical_bands(TP253_binary, TP253_count=None):
    TP253_height = len(TP253_binary)
    TP253_width = len(TP253_binary[0]) if TP253_height else 0
    if TP253_height == 0 or TP253_width == 0:
        return []
    TP253_row_ink = [sum(1 for TP253_value in TP253_row if TP253_value == 0)
                     for TP253_row in TP253_binary]
    if TP253_count is None:
        # The supplied clean vertical glyphs are approximately 24-26 pixels tall.
        TP253_count = max(1, int(round(TP253_height / 25.0)))
    TP253_count = max(1, min(TP253_count, TP253_height // 8))
    TP253_cuts = [0]
    TP253_average = TP253_height / TP253_count
    TP253_previous = 0
    for TP253_part in range(1, TP253_count):
        TP253_target = int(round(TP253_part * TP253_average))
        TP253_radius = max(4, int(TP253_average * 0.24))
        TP253_low = max(TP253_previous + 7, TP253_target - TP253_radius)
        TP253_high = min(TP253_height - 7, TP253_target + TP253_radius)
        if TP253_low > TP253_high:
            TP253_cut = TP253_target
        else:
            # Prefer a genuinely empty row; tie-break by proximity to the expected boundary.
            TP253_cut = min(range(TP253_low, TP253_high + 1),
                            key=lambda TP253_y: (TP253_row_ink[TP253_y],
                                                 abs(TP253_y - TP253_target)))
        TP253_cuts.append(TP253_cut)
        TP253_previous = TP253_cut
    TP253_cuts.append(TP253_height)
    TP253_boxes = []
    for TP253_i in range(len(TP253_cuts) - 1):
        TP253_y1, TP253_y2 = TP253_cuts[TP253_i], TP253_cuts[TP253_i + 1]
        TP253_points = [(TP253_x, TP253_y) for TP253_y in range(TP253_y1, TP253_y2)
                        for TP253_x in range(TP253_width)
                        if TP253_binary[TP253_y][TP253_x] == 0]
        if not TP253_points:
            continue
        TP253_x1 = max(0, min(TP253_x for TP253_x, TP253_y in TP253_points) - 1)
        TP253_x2 = min(TP253_width, max(TP253_x for TP253_x, TP253_y in TP253_points) + 2)
        TP253_top = max(TP253_y1, min(TP253_y for TP253_x, TP253_y in TP253_points) - 1)
        TP253_bottom = min(TP253_y2, max(TP253_y for TP253_x, TP253_y in TP253_points) + 2)
        if TP253_x2 > TP253_x1 and TP253_bottom > TP253_top:
            TP253_boxes.append((TP253_x1, TP253_top, TP253_x2, TP253_bottom))
    return TP253_boxes


def TP253_find_reference_word_images(TP253_input_path):
    """Find the supplied labeled word examples without requiring manually-made folders."""
    TP253_candidates = []
    TP253_input_dir = os.path.dirname(os.path.abspath(TP253_input_path))
    TP253_script_dir = os.path.dirname(os.path.abspath(__file__))
    TP253_candidates.extend([TP253_input_dir,
                             os.path.join(TP253_input_dir, "ditema_clean_vertical_words"),
                             os.path.join(os.getcwd(), "ditema_clean_vertical_words"),
                             os.path.join(TP253_script_dir, "ditema_clean_vertical_words")])
    TP253_seen = set()
    TP253_paths = []
    for TP253_dir in TP253_candidates:
        TP253_dir = os.path.abspath(TP253_dir)
        if TP253_dir in TP253_seen or not os.path.isdir(TP253_dir):
            continue
        TP253_seen.add(TP253_dir)
        for TP253_name in sorted(os.listdir(TP253_dir)):
            if TP253_name.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
                TP253_stem = os.path.splitext(TP253_name)[0].lower()
                if len(TP253_stem) % 2 == 0 and all(TP253_stem[TP253_i:TP253_i+2] in TP253_labels
                                                       for TP253_i in range(0, len(TP253_stem), 2)):
                    TP253_paths.append(os.path.join(TP253_dir, TP253_name))
    return sorted(set(TP253_paths))


def TP253_load_training(TP253_folder, TP253_input_path=None):
    TP253_training = {TP253_label: [] for TP253_label in TP253_labels}
    
    # Load the four supplied isolated reference tiles.
    TP253_reference_folder = (
    r"C:\Users\Student\Desktop\ASSIGNMENT COMP304\training section"
)
    for TP253_label in TP253_labels:
        TP253_reference_path = os.path.join(
            TP253_reference_folder,
            TP253_label,
            TP253_label + ".png"
        )
        if not os.path.isfile(TP253_reference_path):
            print("Reference image not found:", TP253_reference_path)
            continue
        try:
            TP253_rgb = TP253_load_rgb(TP253_reference_path)
            TP253_gray = TP253_to_grayscale(TP253_rgb)
            TP253_binary = TP253_adaptive_binarize(TP253_gray)

            TP253_boxes = TP253_split_vertical_bands(TP253_binary, 1)

            if not TP253_boxes:
                TP253_boxes = TP253_find_components(TP253_binary)

            if TP253_boxes:
                TP253_box = max(
                    TP253_boxes,
                    key=lambda TP253_b:
                        (TP253_b[2] - TP253_b[0]) *
                        (TP253_b[3] - TP253_b[1])
                )
                TP253_tile = TP253_resize_bilinear(
                    TP253_crop_binary(TP253_binary, TP253_box)
                )
                TP253_vector = TP253_flatten(TP253_tile)
                TP253_training[TP253_label].append(TP253_vector)

                print(
                    TP253_label,
                    "reference vector length:",
                    len(TP253_vector)
                )

        except Exception as TP253_error:
            print(
                "Could not load reference:",
                TP253_reference_path,
                TP253_error
            )
    TP253_count = sum(
        len(TP253_training[TP253_label])
        for TP253_label in TP253_labels
    )
    for TP253_label in TP253_labels:
        print(
            TP253_label,
            "reference examples:",
            len(TP253_training[TP253_label])
        )
        for TP253_vector in TP253_training[TP253_label]:
            print("Feature vector length:", len(TP253_vector))
    print("Total isolated reference examples:", TP253_count)

    return TP253_training
        
    

def TP253_order_boxes(TP253_boxes):
    # If boxes overlap horizontally by >15% of the narrower width, use top-to-bottom order.
    TP253_sorted = sorted(TP253_boxes, key=lambda TP253_box: (TP253_box[1], TP253_box[0]))
    TP253_vertical = False
    for TP253_i in range(len(TP253_sorted)):
        for TP253_j in range(TP253_i + 1, len(TP253_sorted)):
            TP253_a = TP253_sorted[TP253_i]
            TP253_b = TP253_sorted[TP253_j]
            TP253_overlap = max(0, min(TP253_a[2], TP253_b[2]) - max(TP253_a[0], TP253_b[0]))
            TP253_width_a = max(1, TP253_a[2] - TP253_a[0])
            TP253_width_b = max(1, TP253_b[2] - TP253_b[0])
            TP253_overlap_ratio = TP253_overlap / max(1, min(TP253_width_a, TP253_width_b))
            if TP253_overlap_ratio > 0.15:
                TP253_vertical = True
    if TP253_vertical:
        return sorted(TP253_boxes, key=lambda TP253_box: (TP253_box[1], TP253_box[0]))
    return sorted(TP253_boxes, key=lambda TP253_box: (TP253_box[0], TP253_box[1]))




def TP253_classify(TP253_vector,TP253_training):
    TP253_best_label= "?"
    TP253_best_distance=float("inf")
    for TP253_label in TP253_labels:
        for TP253_reference in TP253_training[TP253_label]:
            TP253_distance=0.0
            for TP253_i in range(min(len(TP253_vector),len(TP253_reference))):
                TP253_row=TP253_i//28
                if TP253_row<7:
                    TP253_weight=1.5
                elif TP253_row>=21:
                    TP253_weight=0.75
                else:
                    TP253_weight=0
                TP253_difference= TP253_vector[TP253_i]-TP253_reference[TP253_i]
                TP253_distance+=TP253_weight*TP253_difference**2
            if TP253_distance<TP253_best_distance:
                TP253_best_distance=TP253_distance
                TP253_best_label = TP253_label
    return TP253_best_label
            
            

def TP253_order_syllable_boxes(TP253_boxes):  
    TP253_boxes = list(TP253_boxes)
    TP253_alternate_path = False
    for TP253_i in range(len(TP253_boxes)):
        for TP253_j in range(TP253_i + 1, len(TP253_boxes)):
            TP253_x1a, TP253_y1a, TP253_x2a, TP253_y2a = TP253_boxes[TP253_i]
            TP253_x1b, TP253_y1b, TP253_x2b, TP253_y2b = TP253_boxes[TP253_j]
            TP253_overlap = max(
                0,
                min(TP253_x2a, TP253_x2b)
                - max(TP253_x1a, TP253_x1b)
            )
            TP253_width_a = TP253_x2a - TP253_x1a
            TP253_width_b = TP253_x2b - TP253_x1b
            TP253_total_width = min(
                TP253_width_a,
                TP253_width_b
            )
            if TP253_total_width > 0:
                TP253_overlap_ratio = (
                    TP253_overlap / TP253_total_width
                )
                if TP253_overlap_ratio > 0.15:
                    TP253_alternate_path = True

    if TP253_alternate_path:
        TP253_boxes.sort(key=lambda TP253_box: TP253_box[1])
        print("Overlap hook triggered: alternate top-to-bottom path.")
    else:
        TP253_boxes.sort(key=lambda TP253_box: TP253_box[1])
        print("Standard top-to-bottom path.")

    return TP253_boxes


def TP253_process_image(TP253_image_path, TP253_training_folder="training"):
    TP253_rgb = TP253_load_rgb(TP253_image_path)
    TP253_gray = TP253_to_grayscale(TP253_rgb)
    TP253_binary = TP253_adaptive_binarize(TP253_gray)
    TP253_row_profile, TP253_col_profile = TP253_projection_profiles(TP253_binary)
    TP253_boxes = TP253_split_vertical_bands(TP253_binary)
    TP253_boxes = TP253_order_syllable_boxes(TP253_boxes)
    TP253_training = TP253_load_training(TP253_training_folder, TP253_image_path)
    TP253_results = []
    TP253_debug = Image.open(TP253_image_path).convert("RGB")
    TP253_draw = ImageDraw.Draw(TP253_debug)
    for TP253_number, TP253_box in enumerate(TP253_boxes, start=1):
        TP253_x1, TP253_y1, TP253_x2, TP253_y2 = TP253_box
        TP253_crop = TP253_crop_binary(TP253_binary, TP253_box)
        TP253_tile = TP253_resize_bilinear(TP253_crop)
        TP253_vector = TP253_flatten(TP253_tile)
        TP253_label = TP253_classify(TP253_vector, TP253_training)
        TP253_results.append(TP253_label)
        TP253_draw.rectangle(
    (TP253_x1, TP253_y1, TP253_x2 - 1, TP253_y2 - 1),
     outline="red",
     width=1)
    TP253_draw.text(
     (TP253_x1 + 2, TP253_y1 + 2),
     TP253_label,
     fill="blue")
    TP253_debug.save("TP253_segmented_output.png")
    print("Row projection profile:", TP253_row_profile)
    print("Column projection profile:", TP253_col_profile)
    print("Detected boxes:", TP253_boxes)
    print("Translated output:", "".join(TP253_results) if TP253_results else "(no glyphs detected)")
    print("Saved visualization: TP253_segmented_output.png")
    return "".join(TP253_results)

if __name__ == "__main__":
    print("TP253 Ditema tsa Dinoko Translator")
    print("Window:", TP253_window_W, "| M:", TP253_sys_param_M, "| H:", TP253_submission_hour_H, "| D:", TP253_submission_day_D)
    print("Training: uses labeled word images automatically if class folders are absent.")
    TP253_input_path = input("Enter path to the input glyph/word image: ").strip().strip('"')
    if not TP253_input_path:
        print("No input path supplied.")
    elif not os.path.isfile(TP253_input_path):
        print("File not found:", TP253_input_path)
    else:
        TP253_process_image(TP253_input_path)
