import cv2
import numpy

# Функция выделения контуров
def find_contour(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image.copy()

    background = cv2.GaussianBlur(gray, (51, 51), 0)
    shadow_free = cv2.divide(gray, background, scale = 255)
    shadow_free = cv2.normalize(shadow_free, None, 0, 255, cv2.NORM_MINMAX)
    blurred = cv2.GaussianBlur(shadow_free, (3, 3), 0)
    if DEBUG: cv2.imwrite(OUTPUT_FOLDER + '/01_Preprocess.jpg', blurred)

    kernel_roberts_x = numpy.array([[1, 0], [0, -1]], dtype = numpy.float32)
    kernel_roberts_y = numpy.array([[0, 1], [-1, 0]], dtype = numpy.float32)
    grad_x = cv2.filter2D(blurred, cv2.CV_64F, kernel_roberts_x)
    grad_y = cv2.filter2D(blurred, cv2.CV_64F, kernel_roberts_y)
    magnitude = cv2.sqrt(cv2.pow(grad_x, 2) + cv2.pow(grad_y, 2))
    edges = cv2.convertScaleAbs(magnitude)
    if DEBUG: cv2.imwrite(OUTPUT_FOLDER + '/02_Roberts.jpg', edges)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    edges_clean = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
    binary = cv2.adaptiveThreshold(edges_clean, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if DEBUG: cv2.imwrite(OUTPUT_FOLDER + '/03_Binarization.jpg', binary)

    best_contour = None
    max_area = 0
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 1000:
            continue
        epsilon = 0.02 * cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, epsilon, True)
        if len(approx) == 4 and area > max_area:
            max_area = area
            best_contour = approx


    if best_contour is not None and DEBUG:
        output_image = image.copy()
        cv2.drawContours(output_image, [best_contour], -1, (0, 255, 0), 5)
        cv2.imwrite(OUTPUT_FOLDER + '/04_Contour.jpg', output_image)

    return best_contour

# Функция сортировки углов прямоугольного контура
def rectangle_contour_order(points):
    rectangle = numpy.zeros((4, 2), dtype = "float32")
    diff = numpy.diff(points, axis = 1)
    s = points.sum(axis = 1)

    rectangle[0] = points[numpy.argmin(s)]
    rectangle[1] = points[numpy.argmin(diff)]
    rectangle[2] = points[numpy.argmax(s)]
    rectangle[3] = points[numpy.argmax(diff)]

    return rectangle

# Функция исправления перспективы
def correct_image_perspective(image, rect_contour):
    if DEBUG: cv2.imwrite(OUTPUT_FOLDER + '/05_01_PrePerspective.jpg', image)
    rect = rectangle_contour_order(rect_contour)
    (tl, tr, br, bl) = rect

    width_a = numpy.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
    width_b = numpy.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
    max_width = max(int(width_a), int(width_b))

    height_a = numpy.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
    height_b = numpy.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
    max_height = max(int(height_a), int(height_b))

    dst = numpy.array([
        [0, 0],
        [max_width - 1, 0],
        [max_width - 1, max_height - 1],
        [0, max_height - 1]
    ], dtype="float32")
    perspective_image = cv2.warpPerspective(image, cv2.getPerspectiveTransform(rect, dst), (max_width, max_height))
    if DEBUG: cv2.imwrite(OUTPUT_FOLDER + '/05_02_PostPerspective.jpg', perspective_image)

    return perspective_image

# Функция гамма-коррекции
def correct_gamma_image(image, gamma = 1.5):
    normalized = image / 255.0
    corrected = numpy.power(normalized, gamma)
    result = (corrected * 255).astype(numpy.uint8)

    return result

# Функция цветокоррекции
def correct_image_color(img):
    if img is None:
        return None

    img_blur = cv2.GaussianBlur(img, (3, 3), 0)
    norm_planes = []
    for plane in cv2.split(img_blur):
        dilated = cv2.dilate(plane, numpy.ones((7, 7), numpy.uint8))
        bg_img = cv2.medianBlur(dilated, 21)
        bg_img = cv2.GaussianBlur(bg_img, (121, 121), 0)
        norm_img = cv2.divide(plane, bg_img, scale=255)
        norm_planes.append(norm_img)
    result = cv2.merge(norm_planes)

    in_black, in_white = 100, 255
    result = result.astype(numpy.float32)
    result = (result - in_black) * (255.0 / (in_white - in_black))
    result = numpy.clip(result, 0, 255).astype(numpy.uint8)

    kernel = numpy.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
    sharp = cv2.filter2D(result, -1, kernel)
    result = cv2.addWeighted(result, 0.3, sharp, 0.7, 0)

    hsv = cv2.cvtColor(result, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    s = numpy.clip(s.astype(numpy.float32) * 1.5, 0, 255).astype(numpy.uint8)
    result = cv2.cvtColor(cv2.merge([h, s, v]), cv2.COLOR_HSV2BGR)

    b, g, r = cv2.split(result)
    mask_clean = (b > 200) & (g > 200) & (r > 200)
    result[mask_clean] = [255, 255, 255]

    gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 250, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for cnt in contours:
        if cv2.contourArea(cnt) < 30:
            mask = numpy.zeros(gray.shape, numpy.uint8)
            cv2.drawContours(mask, [cnt], -1, 255, -1)
            mean_val = cv2.mean(gray, mask=mask)[0]

            if mean_val > 130:
                cv2.drawContours(result, [cnt], -1, (255, 255, 255), thickness=cv2.FILLED)

    return result


# Функция сканирования изображения
def scan_image(path):
    image = cv2.imread(path)
    if image is None: raise RuntimeError(f"Не удалось загрузить изображение: {path}")

    rect_contour = find_contour(image)
    if rect_contour is None:
        print("Прямоугольный контур не найден. Выделите точки вручную.")
        return None

    rect_contour = rect_contour.reshape(4, 2)
    corrected = correct_image_perspective(image, rect_contour)
    gamma = correct_gamma_image(corrected)
    colorized = correct_image_color(gamma)

    if colorized is not None:
        return cv2.cvtColor(colorized, cv2.COLOR_BGR2RGB)

    return None


DEBUG = False
INPUT_FOLDER = 'test_input'
OUTPUT_FOLDER = 'test_output'

# INPUT = INPUT_FOLDER + '/example_4.jpg'
# def main():
#     result = scan_image(INPUT)
#     if result is not None:
#         cv2.imwrite(OUTPUT_FOLDER + '/07_RESULT.jpg', result)
#     else:
#         print("Результат пустой")
#
#
# if __name__ == "__main__":
#     main()