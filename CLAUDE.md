# Phantasm Blaze — 弹幕射击游戏

## 项目概述

类似东方Project的自由移动弹幕射击游戏。Python + Pygame-CE 技术栈，ECS架构。

## 运行方式

```bash
python main.py
```

## 操作说明

- **方向键/WASD**: 移动
- **Shift**: 低速模式（显示判定点）
- **Z**: 射击
- **X**: 炸弹（清屏）
- **C**: 切换武器
- **ESC**: 返回标题/退出

## 技术架构

### ECS架构 (Entity-Component-System)

- `core/ecs/entity.py` — 实体：ID + 组件字典
- `core/ecs/component.py` — 所有组件定义（纯数据类）
- `core/ecs/world.py` — 世界管理器：实体生命周期、系统注册与执行

### 核心系统 (`core/systems/`)

| 系统 | 职责 | 优先级 |
|------|------|--------|
| InputSystem | 键盘输入 → 速度更新 | 0 |
| MovementSystem | 位置更新 + 边界约束 | 10 |
| EnemyAISystem | 敌人行为模式 | 20 |
| ShootingSystem | 玩家/敌人射击逻辑 | 30 |
| CollisionSystem | 空间分区碰撞检测 | 40 |
| GrazeSystem | 擦弹判定 + 计分 | 50 |
| ItemSystem (via wrapper) | 道具拾取/吸引/效果 | 55 |
| BombSystem | 炸弹清屏 | 58 |
| LifetimeSystem | 实体生命周期管理 | 60 |
| ExplosionSystem | 粒子爆炸特效 | 70 |
| RenderingSystem | 渲染（不在ECS循环中，手动调用） | — |

### 场景管理 (`core/scenes/`)

- `scene_manager.py` — 场景注册与切换
- `title_scene.py` — 标题画面 + 菜单
- `game_scene.py` — 主游戏循环
- `game_over_scene.py` — 结算画面

### 实体工厂 (`entities/`)

- `player.py` — `create_player(world, x, y)`
- `bullet.py` — `create_player_bullet()`, `create_enemy_bullet()`, `create_laser_beam()`
- `enemy.py` — `create_enemy(world, type, x, y, ...)`, `create_boss(world, x, y, phases)`
- `item.py` — `create_item(world, type, x, y)`, `spawn_enemy_drops(world, x, y, type)`

### 数据驱动

- `data/levels/level_1.json` — 关卡时间轴 + Boss配置
- `data/weapons/weapons.json` — 武器配置

## 关键设计决策

1. **RenderingSystem 不在 ECS 循环中**：渲染在 `scene.render()` 中手动调用，与逻辑更新分离
2. **碰撞系统使用空间分区**：64px 网格 + 邻居检查，圆形碰撞判定
3. **对象池** (`utils/pool.py`)：用于子弹和粒子回收，减少GC压力
4. **擦弹系统**：子弹进入擦弹半径但未进入判定点时触发，充能炸弹槽
5. **敌人死亡处理**：在 `GameScene._process_enemy_deaths()` 中统一处理，避免在碰撞回调中修改实体

## 添加新内容

### 新武器
1. 在 `settings.py` 添加 `WEAPON_XXX` 常量
2. 在 `ShootingSystem._fire_player_weapon()` 添加分支
3. 在 `data/weapons/weapons.json` 添加配置

### 新敌人
1. 在 `entities/enemy.py` 的 `create_enemy()` 添加配置
2. 在 `core/resources/resource_manager.py` 的 `create_placeholder_surfaces()` 添加精灵

### 新关卡
1. 创建 `data/levels/level_N.json`（参考 level_1.json 格式）
2. 修改 `SpawnerSystem.load_level()` 路径

### 新弹幕模式
1. 在 `ShootingSystem` 添加 `_pattern_xxx()` 方法
2. 在 `_fire_enemy_pattern()` 添加分支

## 当前状态

MVP版本已完成：
- 玩家移动（高速/低速）+ 判定点显示
- 3种武器（魔法弹、激光、散弹）
- 擦弹系统 + 计分
- 炸弹清屏
- 道具掉落（火力/分数/炸弹碎片/生命碎片）
- 1个完整关卡 + Boss战
- 标题画面 → 游戏 → Game Over 流程

## 待扩展

- 更多关卡和Boss
- 角色选择系统
- 难度选择
- 存档/排行榜
- 音效/音乐系统
- 成就系统
