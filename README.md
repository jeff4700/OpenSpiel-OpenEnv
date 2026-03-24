# OpenSpiel OpenEnv in Lightning Studio

Integration of OpenSpiel games with the OpenEnv framework, optimized for Lightning Studio development. OpenSpiel is DeepMind's collection of 70+ game environments for RL research.

## About

This environment enables reinforcement learning for **game-playing agents** using OpenSpiel, providing access to classic games like Tic-Tac-Toe, Kuhn Poker, 2048, and more. Perfect for researchers and engineers developing RL agents across single-player puzzles, two-player competitive games, and game theory benchmarks.

**Why Use OpenSpiel in Lightning Studio?**
- **Rapid experimentation**: Hot-reload development with instant code updates
- **Isolated environments**: Containerized game instances prevent conflicts
- **Scalable training**: Leverage Lightning's compute resources for parallel experiments
- **Easy sharing**: Publish and collaborate on custom game configurations
- **Production-ready**: Same environment from development to deployment

For complete documentation on observations, actions, rewards, and API reference, see the [full OpenEnv OpenSpiel README](https://github.com/meta-pytorch/OpenEnv/tree/main/src/envs/openspiel_env).

## Supported Games

### Single-Player Games (No Opponent)
1. **Catch** - Move horizontally to catch a falling ball
2. **Cliff Walking** - Navigate grid without falling off cliff (Sutton & Barto benchmark)
3. **2048** - Classic tile-merging puzzle game
4. **Blackjack** - Simplified blackjack (HIT/STAND only)

### Multi-Player Games (with Bot Opponent)
5. **Tic-Tac-Toe** - Classic 3x3 game
6. **Kuhn Poker** - 2-player simplified poker (game theory benchmark)

## Quick Start in Lightning Studio

### Step 1: Launch Interactive Development Session

Start an interactive session with the OpenSpiel environment:

```bash
bash launch.sh openspiel-env:latest 
```

**Note:** If you see an error that the image is not found, give the studio a couple of seconds to fully build the Docker image (it is happening in the background). The initial build may take 5-10 minutes due to OpenSpiel compilation. You can monitor the build progress by checking the Docker build logs:
```bash
# Check if the image is ready
docker images | grep openspiel-env

# If not ready yet, wait a moment and try again
```

This script will:
- Extract the environment code from the Docker image to `~/envs/`
- Start the container with your local code mounted
- Enable **hot-reload** - any changes to the code automatically restart the server
- Expose the API on port 8000

### Step 2: Test Your Environment

Once the container is running, test the game environment:
```bash
python test.py
```
This will verify that the OpenSpiel environment is properly configured and responding to basic commands. It runs a single episode of the Catch game and displays step-by-step progress.

**Test all available games:**
```bash
python test_all_games.py
```
This demonstrates all 6 supported games (Catch, Tic-Tac-Toe, Kuhn Poker, Cliff Walking, 2048, Blackjack) with random action selection.

**Test a specific game:**
```bash
# Run only Tic-Tac-Toe
python test_all_games.py --game tic_tac_toe

# Run only Kuhn Poker
python test_all_games.py --game kuhn_poker
```

### Access the API

- **Internal endpoint**: `http://localhost:8000`
- **External access**: Use Lightning Studio's **Port Viewer** plugin to access the API from outside the studio:
  1. Click the **Port Viewer** plugin button in the right sidebar
  2. Find and click on `openspiel-env` in the list of exposed ports
  3. Click **Public Link** to get a shareable URL (e.g., `https://8000-...litng.ai`)
  4. Use this URL locally to connect to the environment running in your Lightning Studio:
```python
from envs.openspiel_env import OpenSpielEnv, OpenSpielAction

# Connect from your local machine using the public link
env = OpenSpielEnv(base_url="https://8000-...litng.ai")

# Now you can train locally while using the studio's environment
result = env.reset()
action_id = result.observation.legal_actions[0]
result = env.step(OpenSpielAction(action_id=action_id))
print(result)
```

### Step 3: Develop and Iterate

With hot-reload enabled, you can modify the environment code in real-time:
```bash
# Edit the environment code
nano ~/envs/openspiel_env/server/openspiel_environment.py

# Changes automatically trigger server restart
# Test immediately without rebuilding the container
```

**Example workflow**
- Edit `~/envs/openspiel_env/server/configure.yaml` to set game_name: "kuhn_poker"
- Watch the container logs restart automatically
- Run `python test.py`
- See how it plays kuhn_poker this time

**Common modifications:**
- Adjust reward functions for game-specific shaping
- Add new observation features or state representations
- Modify opponent policies for multi-player games
- Tune game parameters and episode lengths

### Step 4: Share Your Environment

When ready to share your custom game configuration or modifications:
```bash
# Tag your image
docker tag openspiel-env:latest <your-registry>/openspiel-env:latest

# Push to registry
docker push <your-registry>/openspiel-env:latest
```

**Automated Publishing with GitHub Actions:**

Add your custom OpenSpiel environment to `~/OpenEnv/.github/workflows/docker-build.yml`:
```yaml
strategy:
  matrix:
    image:
      - name: openspiel-custom
        dockerfile: src/envs/openspiel_env/server/Dockerfile
```

Every push to `main` will automatically build and publish to `ghcr.io/<your-username>/openenv-openspiel-custom:latest`.

## Configuration in Lightning Studio

### configure.yaml

Configure the environment by editing the YAML configuration file in your mounted directory: `~/envs/openspiel_env/server/configure.yaml`

After editing `configure.yaml`, the server will automatically reload with your new settings thanks to hot-reload.

### Available Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `game_name` | `catch` | Game to play (see supported games above) |
| `agent_player` | `0` | Player ID controlled by the agent |
| `opponent_policy` | `random` | Opponent behavior for multi-player games |

**Game Options:**
- `catch` (default): Single-player ball catching game
- `tic_tac_toe`: Two-player perfect information game
- `kuhn_poker`: Two-player imperfect information poker
- `cliff_walking`: Grid world navigation benchmark
- `2048`: Tile-merging puzzle game
- `blackjack`: Simplified card game vs dealer

**Opponent Policy Options (Multi-Player Games Only):**
- `random` (default): Uniform random action selection
- `first`: Always picks first legal action
- `last`: Always picks last legal action

### Example Configuration

**Tic-Tac-Toe with predictable opponent:**
```yaml
game_name: tic_tac_toe
agent_player: 0
opponent_policy: first
```

**Kuhn Poker with random opponent:**
```yaml
game_name: kuhn_poker
agent_player: 0
opponent_policy: random
```

## Game-Specific Information

### 1. Catch (Default)
- **Type**: Single-player
- **Action Space**: 3 actions (left, stay, right)
- **Observation**: 25 dimensions (5x5 grid flattened)
- **Reward**: +1 for catching ball, 0 otherwise
- **Episode Length**: ~10 steps
- **Use Case**: Simple visual tracking and control

### 2. Tic-Tac-Toe
- **Type**: 2-player turn-based, perfect information
- **Players**: Agent (X) vs Bot (O)
- **Action Space**: 9 positions
- **Observation**: 27 dimensions (3x3 board + game state)
- **Reward**: +1 win, -1 loss, 0 draw/mid-game
- **Use Case**: Simple strategic planning

### 3. Kuhn Poker
- **Type**: 2-player turn-based, imperfect information
- **Players**: Agent vs Bot
- **Action Space**: 2 actions (pass/fold, bet/call)
- **Observation**: 6 dimensions (card + betting history)
- **Reward**: Pot winnings (typically -1, 0, +1, +2)
- **Use Case**: Game theory benchmark, bluffing strategies

### 4. Cliff Walking
- **Type**: Single-player grid world
- **Action Space**: 4 actions (up, down, left, right)
- **Observation**: Position encoding
- **Reward**: -1 per step, -100 for falling off cliff
- **Use Case**: Classic RL benchmark from Sutton & Barto

### 5. 2048
- **Type**: Single-player puzzle
- **Action Space**: 4 actions (up, down, left, right)
- **Observation**: 4x4 grid with tile values
- **Reward**: Points from merging tiles
- **Use Case**: Long-horizon planning with stochastic elements

### 6. Blackjack
- **Type**: Single-player vs dealer
- **Action Space**: 2 actions (HIT, STAND)
- **Observation**: Player hand + dealer's visible card
- **Reward**: +1 win, -1 loss, 0 draw
- **Use Case**: Simple decision-making under uncertainty

## Lightning Studio Tips

### Resource Management

- **Memory**: ~300MB for simple games (Catch), ~1GB for complex games (2048)
- **Build Time**: Initial Docker build takes 5-10 minutes (compiles C++ code)
- **Storage**: Minimal (<100MB) for all supported games

### Performance Optimization

For faster experimentation in Lightning Studio:
1. **Start with simple games** (Catch, Tic-Tac-Toe) during development
2. **Use predictable opponents** (`first` or `last` policy) for deterministic testing
3. **Switch to random opponents** for robust evaluation
4. **Scale episodes** based on game complexity:
   - Catch: Short episodes (~10-20 steps)
   - Tic-Tac-Toe: Medium episodes (~5-9 steps)
   - 2048/Cliff Walking: Longer episodes (100+ steps)
5. **Switch** Studio machine for more CPU cores when handling complex games

## References

- [OpenEnv GitHub](https://github.com/meta-pytorch/OpenEnv)
- [Lightning Studio Documentation](https://lightning.ai/docs)
- [OpenSpiel Paper (2019)](https://arxiv.org/abs/1908.09453)
- [OpenSpiel GitHub](https://github.com/google-deepmind/open_spiel)
- [OpenSpiel Documentation](https://openspiel.readthedocs.io/)
