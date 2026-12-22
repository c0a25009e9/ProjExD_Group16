import sys
import pygame
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 初期設定
pygame.init()
WIDTH, HEIGHT = 800, 400
FPS = 60

# 色の定義
SKY_BLUE = (135, 206, 235)
GROUND_GREEN = (34, 139, 34)
DIRT_BROWN = (139, 69, 19)
PLAYER_RED = (220, 20, 60)
TEXT_BLACK = (20, 20, 20)
TEXT_WHITE = (255, 255, 255)

# ウィンドウとフォントの設定
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("スクロール・ジャンプゲーム")
clock = pygame.time.Clock()
title_font = pygame.font.SysFont(None, 64)
font = pygame.font.SysFont(None, 48)
small_font = pygame.font.SysFont(None, 32)


def main() -> None:
    # ゲーム状態（"START", "PLAYING", "GAME_OVER"）
    game_state = "START"

    # プレイヤーの設定
    player_size = 40
    player_x = 120
    ground_y = HEIGHT - 80
    player_y = ground_y - player_size
    vel_y = 0.0
    gravity = 0.8
    jump_power = -15.0
    is_grounded = True

    # マップと落とし穴の設定
    scroll_speed = 6
    pit_interval = 450
    pit_width = 110
    pits: list[float] = [600 + i * pit_interval for i in range(4)]

    score = 0

    def reset_game() -> None:
        """ゲームの状態を初期化する"""
        nonlocal player_y, vel_y, is_grounded, pits, score, game_state
        player_y = ground_y - player_size
        vel_y = 0.0
        is_grounded = True
        pits = [600 + i * pit_interval for i in range(4)]
        score = 0
        game_state = "PLAYING"

    while True:
        # イベント処理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                # 1. スタート画面での操作
                if game_state == "START":
                    if event.key == pygame.K_SPACE:
                        game_state = "PLAYING"

                # 2. プレイ中の操作
                elif game_state == "PLAYING":
                    if event.key == pygame.K_SPACE and is_grounded:
                        vel_y = jump_power
                        is_grounded = False

                # 3. ゲームオーバー時の操作
                elif game_state == "GAME_OVER":
                    if event.key == pygame.K_r:
                        reset_game()

        # プレイ中のみゲームロジックを更新
        if game_state == "PLAYING":
            # 落とし穴のスクロール
            for i in range(len(pits)):
                pits[i] -= scroll_speed

            if pits[0] + pit_width < 0:
                pits.pop(0)
                pits.append(pits[-1] + pit_interval)
                score += 1

            # プレイヤーの落下・ジャンプ計算
            vel_y += gravity
            player_y += vel_y

            # 落とし穴の判定
            over_pit = False
            for px in pits:
                if player_x > px and (player_x + player_size) < (px + pit_width):
                    over_pit = True
                    break

            # 着地判定
            if not over_pit and player_y + player_size >= ground_y:
                if player_y + player_size - vel_y <= ground_y + 10:
                    player_y = ground_y - player_size
                    vel_y = 0.0
                    is_grounded = True
            else:
                is_grounded = False

            # 落下によるゲームオーバー判定
            if player_y > HEIGHT:
                game_state = "GAME_OVER"

        # --- 描画処理 ---
        screen.fill(SKY_BLUE)

        # 地面の描画
        pygame.draw.rect(screen, DIRT_BROWN, (0, ground_y, WIDTH, HEIGHT - ground_y))
        pygame.draw.rect(screen, GROUND_GREEN, (0, ground_y, WIDTH, 15))

        # プレイ中・ゲームオーバー時は落とし穴を描画
        if game_state in ("PLAYING", "GAME_OVER"):
            for px in pits:
                pygame.draw.rect(screen, SKY_BLUE, (px, ground_y, pit_width, HEIGHT - ground_y))

        # プレイヤーの描画（スタート画面でも地面の上に待機表示）
        pygame.draw.rect(screen, PLAYER_RED, (player_x, player_y, player_size, player_size))

        # 状態ごとのUI描画
        if game_state == "START":
            title_text = title_font.render("PIT JUMP GAME", True, TEXT_BLACK)
            start_text = small_font.render("Press SPACE to Start", True, TEXT_BLACK)
            guide_text = small_font.render("SPACE: Jump over pits", True, TEXT_WHITE)

            screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 90))
            screen.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, 170))
            screen.blit(guide_text, (WIDTH // 2 - guide_text.get_width() // 2, 220))

        elif game_state == "PLAYING":
            score_text = small_font.render(f"SCORE: {score}", True, TEXT_BLACK)
            screen.blit(score_text, (20, 20))

        elif game_state == "GAME_OVER":
            score_text = small_font.render(f"SCORE: {score}", True, TEXT_BLACK)
            over_text = font.render("GAME OVER", True, PLAYER_RED)
            retry_text = small_font.render("Press 'R' to Restart", True, TEXT_BLACK)

            screen.blit(score_text, (20, 20))
            screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(retry_text, (WIDTH // 2 - retry_text.get_width() // 2, HEIGHT // 2 + 10))

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
