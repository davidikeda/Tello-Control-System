# Tello Control System
# David Ikeda 3/3/26

from djitellopy import Tello
import pygame
import time
import cv2

gStatus = ""
pygame.init()
pygame.joystick.init()
screen = pygame.display.set_mode((640, 480))
pygame.display.set_caption("Tello Control System")

font = pygame.font.SysFont("Arial", 18)

SPEED = 50
DEADZONE = 0.15


def main():
    drone = Tello()

    status = "Initializing..."

    # controller init logic
    try:
        joystickCount = pygame.joystick.get_count()
        if joystickCount > 0:
            controller = pygame.joystick.Joystick(0)
            controller.init()
            status = "Controller Connected"
            print(f"Controller connected: {controller.get_name()}")
        else:
            controller = None
            status = "No Controller Detected (Keyboard Mode)"
            print("No controller detected. Using keyboard controls.")
    except Exception as e:
        controller = None
        status = "Controller Init Failed"
        print(f"Error initializing controller: {e}. Using keyboard controls.")

    try:
        drone.connect()
        drone.streamon()
        frame_read = drone.get_frame_read()
        status = "Connected"
        print(f"Connected. Battery: {drone.get_battery()}%")

        drone.takeoff()
        print("Taking Off...")
        time.sleep(3)

        lb, fb, ud, yaw = 0, 0, 0, 0

        running = True
        clock = pygame.time.Clock()

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        fb = SPEED
                    elif event.key == pygame.K_DOWN:
                        fb = -SPEED
                    elif event.key == pygame.K_LEFT:
                        lb = -SPEED
                    elif event.key == pygame.K_RIGHT:
                        lb = SPEED
                    elif event.key == pygame.K_t:
                        ud = SPEED
                    elif event.key == pygame.K_g:
                        ud = -SPEED
                    elif event.key == pygame.K_q:
                        yaw = -SPEED
                    elif event.key == pygame.K_e:
                        yaw = SPEED
                    elif event.key == pygame.K_l:
                        drone.land()
                        running = False
                    elif event.key == pygame.K_ESCAPE:
                        drone.land()
                        status = "Running Emergency Landing"
                        running = False

                if event.type == pygame.KEYUP:
                    if event.key in [pygame.K_UP, pygame.K_DOWN]:
                        fb = 0
                    elif event.key in [pygame.K_LEFT, pygame.K_RIGHT]:
                        lb = 0
                    elif event.key in [pygame.K_t, pygame.K_g]:
                        ud = 0
                    elif event.key in [pygame.K_q, pygame.K_e]:
                        yaw = 0

            # controller polling
            if controller:
                pygame.event.pump()

                lx = controller.get_axis(0)
                ly = controller.get_axis(1)
                rx = controller.get_axis(3)
                ry = controller.get_axis(4)

                lx = 0 if abs(lx) < DEADZONE else lx
                ly = 0 if abs(ly) < DEADZONE else ly
                rx = 0 if abs(rx) < DEADZONE else rx
                ry = 0 if abs(ry) < DEADZONE else ry

                lb = int(lx * SPEED)
                fb = int(-ly * SPEED)
                yaw = int(rx * SPEED)
                ud = int(-ry * SPEED)

                if controller.get_button(0):
                    drone.land()
                    running = False

                if controller.get_button(1):
                    status = "Running Emergency Landing"
                    drone.land()
                    running = False

            drone.send_rc_control(lb, fb, ud, yaw)

            frame = frame_read.frame
            if frame is not None:
                frame = cv2.resize(frame, (640, 480))
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
                screen.blit(frame, (0, 0))

            # status overlay
            text_surface = font.render(status, True, (255, 0, 0))
            screen.blit(text_surface, (10, 10))

            pygame.display.update()

            clock.tick(50)

            if int(time.time()) % 5 == 0:
                print(f"Battery: {drone.get_battery()}%")

    except Exception as e:
        status = "Connection Failed"
        print(f"Connection failed: {e}")
        time.sleep(3)
        return

    finally:
        print("Landing...")
        status = "Landing"
        drone.land()
        drone.streamoff()
        drone.end()
        pygame.quit()
        print("Disconnected")

main()