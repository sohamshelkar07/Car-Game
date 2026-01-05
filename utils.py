import pygame
pygame.init()

def scale_image(img,factor):
    size = round(img.get_width()*factor),round(img.get_height()*factor)
    return pygame.transform.scale(img , size)

def blit_rotate_center(win,image,top_left,angle):
    rotated_image = pygame.transform.rotate(image,angle)
    new_rect = rotated_image.get_rect(center = image.get_rect(topleft = top_left).center)

    # in pygame image can be rotated from top left corner only but by using upper line we are transporting the x-y axis of image
    # from top left(default) to center of image to avoid distortion

    win.blit(rotated_image,new_rect.topleft)