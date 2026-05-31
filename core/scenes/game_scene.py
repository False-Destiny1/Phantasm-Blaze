"""Main game scene - the core gameplay loop."""

import pygame
from core.scenes.scene_manager import Scene
from core.ecs.world import World
from core.ecs.component import (
    Position, Velocity, Health, PlayerControlled, Enemy, BossData,
    ScrollBackground, ColliderGroup, Item, Bullet, Weapon
)
from core.systems.input_system import InputSystem
from core.systems.movement import MovementSystem
from core.systems.rendering import RenderingSystem
from core.systems.collision import CollisionSystem
from core.systems.graze import GrazeSystem
from core.systems.shooting import ShootingSystem
from core.systems.enemy_ai import EnemyAISystem
from core.systems.spawner import SpawnerSystem
from core.systems.item_system import ItemSystem
from core.systems.explosion import ExplosionSystem
from core.systems.bomb_system import BombSystem
from core.systems.lifetime import LifetimeSystem
from core.resources.resource_manager import ResourceManager
from entities.player import create_player
from entities.item import spawn_enemy_drops
import settings


class GameScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.world = World()
        self.screen = None

    def enter(self):
        self.world.clear()
        self.screen = pygame.display.get_surface()

        # Create systems
        self.input_system = InputSystem()
        self.movement_system = MovementSystem()
        self.rendering_system = RenderingSystem(self.screen)
        self.collision_system = CollisionSystem()
        self.graze_system = GrazeSystem()
        self.enemy_ai_system = EnemyAISystem()
        self.spawner_system = SpawnerSystem()
        self.item_system = ItemSystem()
        self.explosion_system = ExplosionSystem()
        self.bomb_system = BombSystem(self.input_system, self.explosion_system, self.item_system)
        self.lifetime_system = LifetimeSystem()
        self.shooting_system = ShootingSystem(self.input_system)

        # Register systems (order matters)
        self.world.register_system(self.input_system, priority=0)
        self.world.register_system(self.movement_system, priority=10)
        self.world.register_system(self.enemy_ai_system, priority=20)
        self.world.register_system(self.shooting_system, priority=30)
        self.world.register_system(self.collision_system, priority=40)
        self.world.register_system(self.graze_system, priority=50)
        self.item_system_ref = ItemUpdateSystem(self.item_system)
        self.world.register_system(self.item_system_ref, priority=55)
        self.world.register_system(self.bomb_system, priority=58)
        self.world.register_system(self.lifetime_system, priority=60)
        self.world.register_system(self.explosion_system, priority=70)

        # Create background entity
        bg = self.world.create_entity()
        bg.add_component(ScrollBackground(speed=0.5))

        # Create player
        self.player = create_player(self.world)

        # Load level
        self.spawner_system.load_level("data/levels/level_1.json")

        # Game state
        self.game_over = False
        self.level_cleared = False
        self.game_over_timer = 0
        self.level_clear_timer = 0
        self.fps = 60.0

    def update(self, dt: float):
        if self.game_over:
            self.game_over_timer += 1
            if self.game_over_timer > 120:
                self.manager.switch_to("game_over")
            return

        if self.level_cleared:
            self.level_clear_timer += 1
            if self.level_clear_timer > 180:
                self.manager.switch_to("game_over")
            return

        # Update weapon level from power
        player_weapon = self.player.get_component(Weapon)
        if player_weapon:
            player_weapon.level = self.item_system.get_weapon_level()

        # Spawn enemies
        self.spawner_system.update(self.world, dt)

        # Update all ECS systems
        self.world.update(dt)

        # Handle enemy deaths
        self._process_enemy_deaths()

        # Handle player death
        self._process_player_state()

        # Check level completion
        if self.spawner_system.check_boss_defeated(self.world):
            self.level_cleared = True

        # Add graze score
        self.item_system.score += self.graze_system.graze_score
        self.graze_system.graze_score = 0

    def _process_enemy_deaths(self):
        for entity in self.world.get_entities_with(Enemy, Health):
            health = entity.get_component(Health)
            enemy = entity.get_component(Enemy)
            if health.current <= 0:
                pos = entity.get_component(Position)
                self.item_system.score += enemy.score_value

                # Spawn explosion
                color = (255, 200, 50) if enemy.enemy_type != settings.ENEMY_BOSS else (255, 100, 100)
                count = 20 if enemy.enemy_type != settings.ENEMY_BOSS else 60
                self.explosion_system.spawn_explosion(pos.x, pos.y, color, count)

                # Spawn drops
                spawn_enemy_drops(self.world, pos.x, pos.y, enemy.enemy_type)

                self.world.destroy_entity(entity.id)

    def _process_player_state(self):
        health = self.player.get_component(Health)
        pc = self.player.get_component(PlayerControlled)

        if health.current <= 0:
            self.item_system.lives -= 1
            if self.item_system.lives <= 0:
                self.game_over = True
                return

            # Respawn player
            health.current = health.max_hp
            pos = self.player.get_component(Position)
            pos.x = settings.SCREEN_WIDTH / 2
            pos.y = settings.SCREEN_HEIGHT - 100
            pc.invincible_timer = settings.PLAYER_SPAWN_PROTECT_TIME
            pc.spawn_protect_timer = settings.PLAYER_SPAWN_PROTECT_TIME

            # Lose some power
            self.item_system.power_level = max(0, self.item_system.power_level - 20)

            self.explosion_system.spawn_explosion(pos.x, pos.y, (100, 150, 255), 25)

        # Update invincibility timers
        if pc.invincible_timer > 0:
            pc.invincible_timer -= 1
        if pc.spawn_protect_timer > 0:
            pc.spawn_protect_timer -= 1

    def render(self, screen: pygame.Surface):
        # Render ECS world (includes background)
        # The rendering system handles this via world.update
        # But we need to call it manually since we separated update and render
        self.rendering_system.update(self.world, 0)

        # Render graze effects
        self.graze_system.render(screen)

        # Render explosions
        self.explosion_system.render(screen)

        # Render bomb effect
        self.bomb_system.render(screen)

        # Render HUD
        self._render_hud(screen)

        # Render boss HP bar
        self._render_boss_hp(screen)

        # Render spell card name
        self._render_spell_card(screen)

        # Level clear message
        if self.level_cleared:
            rm = ResourceManager()
            font = rm.get_font(None, 64)
            text = font.render("STAGE CLEAR!", True, (255, 255, 100))
            screen.blit(text, (settings.SCREEN_WIDTH // 2 - text.get_width() // 2,
                               settings.SCREEN_HEIGHT // 2 - 32))

        # Game over message
        if self.game_over:
            rm = ResourceManager()
            font = rm.get_font(None, 64)
            alpha = min(255, self.game_over_timer * 4)
            text = font.render("GAME OVER", True, (255, 80, 80))
            text.set_alpha(alpha)
            screen.blit(text, (settings.SCREEN_WIDTH // 2 - text.get_width() // 2,
                               settings.SCREEN_HEIGHT // 2 - 32))

    def _render_hud(self, screen: pygame.Surface):
        rm = ResourceManager()
        font = rm.get_font(None, 28)
        font_small = rm.get_font(None, 22)

        # Left side: Score and Graze
        score_text = font.render(f"Score: {self.item_system.score:,}", True, (255, 255, 255))
        screen.blit(score_text, (20, 15))

        graze_text = font_small.render(f"Graze: {self.graze_system.graze_count}", True, (200, 200, 255))
        screen.blit(graze_text, (20, 48))

        # Right side: Lives, Bombs, Weapon
        # Lives
        for i in range(self.item_system.lives):
            pygame.draw.circle(screen, (255, 100, 100),
                               (settings.SCREEN_WIDTH - 180 + i * 22, 25), 8)

        # Bombs
        for i in range(self.item_system.bombs):
            pygame.draw.circle(screen, (100, 200, 255),
                               (settings.SCREEN_WIDTH - 180 + i * 22, 50), 8)

        # Weapon type
        player_weapon = self.player.get_component(Weapon)
        if player_weapon:
            weapon_names = {
                "magic_bolt": "Magic Bolt",
                "laser": "Laser",
                "spread": "Spread"
            }
            name = weapon_names.get(player_weapon.weapon_type, "Unknown")
            weapon_text = font_small.render(f"Weapon: {name} Lv.{player_weapon.level}",
                                            True, (200, 255, 200))
            screen.blit(weapon_text, (settings.SCREEN_WIDTH - 200, 75))

        # FPS
        fps = int(self.clock.get_fps()) if hasattr(self, 'clock') else 60
        fps_text = font_small.render(f"FPS: {fps}", True, (100, 100, 100))
        screen.blit(fps_text, (settings.SCREEN_WIDTH - 100, settings.SCREEN_HEIGHT - 25))

    def _render_boss_hp(self, screen: pygame.Surface):
        for entity in self.world.get_entities_with(Enemy, BossData, Health):
            health = entity.get_component(Health)
            boss = entity.get_component(BossData)

            # HP bar
            bar_width = 400
            bar_height = 12
            bar_x = settings.SCREEN_WIDTH // 2 - bar_width // 2
            bar_y = 15

            # Background
            pygame.draw.rect(screen, (60, 20, 20), (bar_x, bar_y, bar_width, bar_height))
            # HP fill
            hp_ratio = max(0, health.current / health.max_hp)
            fill_width = int(bar_width * hp_ratio)
            color = (255, 50, 50) if hp_ratio > 0.3 else (255, 150, 50)
            pygame.draw.rect(screen, color, (bar_x, bar_y, fill_width, bar_height))
            # Border
            pygame.draw.rect(screen, (200, 200, 200), (bar_x, bar_y, bar_width, bar_height), 2)

            break

    def _render_spell_card(self, screen: pygame.Surface):
        for entity in self.world.get_entities_with(BossData):
            boss = entity.get_component(BossData)
            if boss.spell_card_name:
                rm = ResourceManager()
                font = rm.get_font(None, 24)
                text = font.render(f"~ {boss.spell_card_name} ~", True, (255, 200, 255))
                screen.blit(text, (settings.SCREEN_WIDTH // 2 - text.get_width() // 2, 35))
            break


class ItemUpdateSystem:
    """Wrapper to run item_system.update in the ECS pipeline."""

    def __init__(self, item_system):
        self.item_system = item_system

    def update(self, world, dt: float):
        self.item_system.update(world, dt)

        # Process item pickups
        for entity in world.get_entities_with(Item, ColliderGroup):
            item = entity.get_component(Item)
            if item.attracted:
                self.item_system.handle_pickup(item.item_type, item.value)
