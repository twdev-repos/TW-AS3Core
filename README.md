# TWCoreAS3 - ASSS Bot Core Library

- KrynetiX, 2026 Adaptation of TWCore (stripped to basic core) for ASSS test zone. (01/31/2026)

## ⚡ This is a CORE LIBRARY - Not a Standalone Bot

**TWCoreAS3** is a pure foundational framework that other bots extend from. This is NOT a ready-to-run bot application - it provides the infrastructure layer that game bots (StaffBot, PubBot, EventBot, etc.) are built on top of.

### What This Provides
- Bot lifecycle management and multi-bot orchestration
- Network protocol implementation for Subspace/Continuum
- Event system with game event types
- Command parsing and execution framework
- Game state tracking (players, ships, flags, arenas)
- Database connectivity and SQL management

### Key Feature: Automatic Server Detection

**Auto-detects whether connected to Subgame or ASSS servers** and automatically adjusts commands accordingly. No manual configuration needed - the framework identifies the server type during login and adapts all subsequent commands.

## ASSS Compatibility

### How Server Detection Works

The framework automatically detects server type during the login sequence:

**Detection Logic:**
- Defaults to ASSS mode on connection
- If packet 0x31 ("past login sequence") is received → switches to Subgame mode
- ASSS servers don't send packet 0x31, so absence = ASSS confirmed

```java
// In Session.java - defaults to ASSS
private boolean m_connectedToAsss = true;

// In GamePacketInterpreter.java - packet 0x31 indicates Subgame
case 0x31:
    m_session.setServerType(false);  // Not ASSS
    break;
```

### ASSS-Specific Adaptations

**1. Login Sequence Modified**
- ASSS doesn't send packet 0x31 like Subgame does
- Login completion logic moved to password response handler
- Ensures successful connection to both server types

**2. Command Translation (30+ methods in BotAction.java)**

All commands that differ between Subgame and ASSS are automatically translated:

```java
// Example: sendArenaMessage()
if(m_botSession.isConnectedToAsss()) {
    sendUnfilteredPublicMessage("?aa " + message);  // ASSS uses chat command
} else {
    m_packetGenerator.sendArenaMessage(message);    // Subgame uses packet
}
```

**Commands automatically adapted:**
- `sendArenaMessage()` → `?aa` on ASSS
- `sendZoneMessage()` → `?az` on ASSS  
- `spec()` → `?specall` on ASSS
- `toggleLocked()` → `?lockarena/?unlockarena` on ASSS
- `setDoors()` → `?seta Door:Doormode=` on ASSS
- `warpFreqToLocation()` → `?warpto` on ASSS
- Plus 20+ more methods throughout BotAction.java

**3. Player Lock Status Tracking**
- Added `m_locked` field in Player class for ASSS `?lock` command status

### Requirements for ASSS

**Required ASSS Module:** `subgame_compat`  
The ASSS server must have the subgame compatibility module loaded for full protocol support.

## Quick Reference

```bash
# Run the framework
java twcore.core.Start setup.cfg
java twcore.core.Start /path/to/custom/setup.cfg

# Package structure
twcore.core           # Core classes (Start, Session, BotAction, SubspaceBot, etc.)
twcore.core.command   # Command parsing and handling
twcore.core.events    # Game event definitions (30+ event types)
twcore.core.game      # Game objects (Arena, Player, Ship, Flag, etc.)
twcore.core.net       # Network protocol handling
twcore.core.sql       # Database connectivity
twcore.core.stats     # Player statistics tracking
twcore.core.util      # Utility classes
twcore.core.lvz       # LVZ (Level Visuals Zone) management
twcore.core.helper    # Plugin/helper system
```

## Architecture

```
Start.java (Entry Point)
    │
    ▼
HubBot (Central Bot Manager)
├── BotQueue (spawns/manages child bots)
├── CommandInterpreter (processes commands)
└── OperatorList (access control)
    │
    ├──────┬──────┐
    ▼      ▼      ▼
Session  Session  Session  (Each bot runs in its own Session thread)
    │      │      │
    └──────┴──────┘
           │
           ▼
    CoreData (Shared Resources)
    ├── SQLManager
    ├── InterProcessCommunicator
    ├── BotSettings
    └── OperatorList
```

## Directory Structure

```
TWCoreAS3/
├── *.java                    # Core classes (11 files)
│   ├── Start.java            # Entry point - loads config, starts HubBot
│   ├── HubBot.java           # Central hub managing all child bots
│   ├── Session.java          # Individual bot session/thread management
│   ├── SubspaceBot.java      # Abstract base class for all bots
│   ├── BotAction.java        # Main API for bot operations (3,900+ lines)
│   ├── BotSettings.java      # Configuration loader
│   ├── BotQueue.java         # Bot spawning queue
│   ├── CoreData.java         # Shared data between bots
│   ├── EventRequester.java   # Event subscription system
│   ├── OperatorList.java     # Access control/permissions
│   └── AdaptiveClassLoader.java  # Dynamic class loading
│
├── command/                  # Command system (11 files)
│   ├── CommandInterpreter.java
│   ├── ItemCommand.java
│   └── TempSettingsManager.java
│
├── events/                   # Game events (30 files)
│   ├── Message.java          # Chat messages (public, private, team, etc.)
│   ├── PlayerEntered.java    # Player joins arena
│   ├── PlayerLeft.java       # Player leaves arena
│   ├── PlayerDeath.java      # Player killed
│   ├── PlayerPosition.java   # Position updates
│   ├── FlagClaimed.java      # Flag captured
│   └── ... (24+ more event types)
│
├── game/                     # Game objects (11 files)
│   ├── Arena.java            # Arena state, player/flag tracking
│   ├── Player.java           # Player data (position, stats, status)
│   ├── Ship.java             # Ship type definitions (1-8)
│   ├── Team.java             # Team management
│   └── Flag.java             # Flag state
│
├── net/                      # Network layer (7 files)
│   ├── GamePacketGenerator.java   # Creates outgoing packets
│   ├── GamePacketInterpreter.java # Parses incoming packets
│   ├── SSEncryption.java     # Subspace protocol encryption
│   ├── Sender.java           # Outbound packet queue
│   └── Receiver.java         # Inbound packet queue
│
├── sql/                      # Database (4 files)
│   ├── SQLManager.java       # Database operations
│   ├── SQLConnectionPool.java
│   └── SQLBackgroundQueue.java
│
├── stats/                    # Statistics (7 files)
│   ├── Statistics.java       # Stat calculations
│   └── DBPlayerData.java     # Player database records
│
├── util/                     # Utilities (13+ files)
│   ├── Tools.java            # General utilities
│   ├── ByteArray.java        # Byte manipulation
│   └── InterProcessCommunicator.java  # Bot-to-bot messaging
│
└── lvz/                      # LVZ graphics (6 files)
    ├── LvzManager.java
    └── LvzObject.java
```

## Key Classes and Their Responsibilities

| Class | File | Purpose |
|-------|------|---------|
| `Start` | Start.java:18 | Application entry point, config loading |
| `HubBot` | HubBot.java | Central bot spawning and management |
| `Session` | Session.java | Per-bot thread, network I/O, event loop |
| `SubspaceBot` | SubspaceBot.java | Abstract base class all bots extend |
| `BotAction` | BotAction.java | Main bot API - messaging, game control, scheduling |
| `Arena` | game/Arena.java | Player/flag tracking in current arena |
| `Player` | game/Player.java | Individual player state and data |
| `EventRequester` | EventRequester.java | Event subscription management |
| `GamePacketGenerator` | net/GamePacketGenerator.java | Creates SS protocol packets |
| `GamePacketInterpreter` | net/GamePacketInterpreter.java | Parses incoming packets into events |
---

## Coding Conventions

### Naming Conventions
- **Member variables**: Prefixed with `m_` (e.g., `m_playerName`, `m_botAction`)
- **Static final constants**: UPPER_SNAKE_CASE (e.g., `ARENA_MESSAGE`, `TOTAL_NUMBER`)
- **Classes**: PascalCase (e.g., `BotAction`, `PlayerEntered`)
- **Methods**: camelCase (e.g., `getPlayerID()`, `sendArenaMessage()`)
- **Packages**: lowercase dot notation (e.g., `twcore.core.events`)

### Code Style
- Opening braces on same line for methods
- JavaDoc comments for all public classes and methods
- Single empty line between method groups
- Import statements organized by package

### Event Handling Pattern
```java
// 1. Request the event in your bot's constructor or handleEvent(LoggedOn)
EventRequester req = m_botAction.getEventRequester();
req.request(EventRequester.MESSAGE);
req.request(EventRequester.PLAYER_ENTERED);

// 2. Override the handler method
public void handleEvent(Message event) {
    if (event.getMessageType() == Message.PRIVATE_MESSAGE) {
        String msg = event.getMessage();
        String sender = event.getMessager();
        // Handle command...
    }
}
```

### BotAction Usage Pattern
```java
// Messaging
m_botAction.sendPublicMessage("Hello arena!");
m_botAction.sendPrivateMessage(playerName, "Hello!");
m_botAction.sendArenaMessage("Arena-wide announcement");

// Player operations
m_botAction.setShip(playerName, Ship.WARBIRD);
m_botAction.setFreq(playerName, 0);
m_botAction.spec(playerName);
m_botAction.warp(playerName, 512, 512);

// Task scheduling
m_botAction.scheduleTask(new TimerTask() {
    public void run() { /* code */ }
}, 5000);  // Run after 5 seconds

m_botAction.scheduleTask(task, 1000, 5000);  // Initial delay, then repeat
```

## Creating a New Bot

1. Create a new class extending `SubspaceBot`:

```java
package twcore.bots.mybot;

import twcore.core.BotAction;
import twcore.core.EventRequester;
import twcore.core.SubspaceBot;
import twcore.core.events.LoggedOn;
import twcore.core.events.Message;

public class mybot extends SubspaceBot {

    public mybot(BotAction botAction) {
        super(botAction);
    }

    @Override
    public void handleEvent(LoggedOn event) {
        // Request events you want to handle
        EventRequester req = m_botAction.getEventRequester();
        req.request(EventRequester.MESSAGE);
        req.request(EventRequester.PLAYER_ENTERED);

        // Join initial arena
        m_botAction.joinArena("myarena");
    }

    @Override
    public void handleEvent(Message event) {
        if (event.getMessageType() == Message.PRIVATE_MESSAGE) {
            String cmd = event.getMessage().toLowerCase();
            if (cmd.equals("!hello")) {
                m_botAction.sendPrivateMessage(
                    event.getMessager(),
                    "Hello there!"
                );
            }
        }
    }
}
```

2. Create a configuration file `mybot.cfg` in the bot's directory.

3. Load the bot via HubBot command: `!load mybot`

## Important Considerations

### Player Identification Limitations
From `Player.java` and `Arena.java`:
- **Name truncation**: Only 19 of 23 possible characters are stored
- **Player ID reuse**: IDs are arena-specific and may be reused when players leave
- **Recommendation**: Use `getPlayer(ID)` over `getPlayer(name)` when possible

### Position Data Reliability
From `EventRequester.java`:
- Position packets are only received for players within radar range
- TWCore does NOT use positional prediction algorithms
- Call `m_botAction.setPlayerPositionUpdating()` for more reliable position data

### Thread Safety
- Each bot runs in its own `Session` thread
- Arena data structures use `Collections.synchronizedMap()`
- TimerTasks are tracked with `WeakHashMap` for automatic cleanup

### Message Types (Message.java)
```java
Message.ARENA_MESSAGE        // 0x01 - Arena-wide message
Message.PUBLIC_MACRO_MESSAGE // 0x02 - Public macro
Message.PUBLIC_MESSAGE       // 0x04 - Public chat
Message.TEAM_MESSAGE         // 0x08 - Team chat
Message.PRIVATE_MESSAGE      // 0x20 - Private message (in-arena)
Message.REMOTE_PRIVATE_MESSAGE // 0x80 - Remote PM (cross-arena)
Message.CHAT_MESSAGE         // 0x200 - Chat channel
Message.ALERT_MESSAGE        // 0x400 - Alert command (?cheater, etc.)
```

### Ship Types (Ship.java)
```java
Ship.WARBIRD    = 1
Ship.JAVELIN    = 2
Ship.SPIDER     = 3
Ship.LEVIATHAN  = 4
Ship.TERRIER    = 5
Ship.WEASEL     = 6
Ship.LANCASTER  = 7
Ship.SHARK      = 8
Ship.SPECTATOR  = 0
```

## Configuration Files

### setup.cfg (Main Configuration)
```
Server=hostname.or.ip
Port=5000
Main Login=BotUsername
Main Password=password
Sysop Password=sysoppass
Core Location=/path/to/twcore/
Exception Log=/path/to/exceptions.log
DebugOutput=0
DefaultSpectateTime=5000
```

### corecfg/sql.cfg (Database)
```
Driver=com.mysql.jdbc.Driver
ConnectionURL=jdbc:mysql://localhost:3306/database
Username=user
Password=pass
```

## Build and Run

This is a pure Java project with no external dependencies (uses only Java Standard Library):

```bash
# Compile (from project root)
javac -d bin $(find . -name "*.java")

# Run
java -cp bin twcore.core.Start setup.cfg
```

No build system (Maven/Gradle) is configured. IDE-based compilation is recommended.

## Common BotAction Methods Reference

### Messaging
- `sendPublicMessage(String)` - Public chat
- `sendPrivateMessage(String name, String msg)` - PM to player
- `sendArenaMessage(String)` - Arena-wide (adapts to server type)
- `sendZoneMessage(String)` - Zone-wide (adapts to server type)
- `sendTeamMessage(String)` - Team chat
- `sendSmartPrivateMessage(String name, String msg)` - Auto-selects local/remote PM

### Game Operations
- `setShip(String name, int ship)` - Change player's ship
- `setFreq(String name, int freq)` - Change player's frequency
- `spec(String name)` - Spectate player (adapts to server type)
- `warp(String name, int x, int y)` - Warp player to coordinates
- `prize(String name, int prize)` - Give prize to player
- `toggleLocked()` - Lock/unlock arena (adapts to server type)

### Information Retrieval
- `getPlayer(String name)` - Get Player object by name
- `getPlayer(int id)` - Get Player object by ID
- `getPlayerIterator()` - Iterate all players in arena
- `getArenaName()` - Current arena name
- `getBotName()` - Bot's name

### Task Scheduling
- `scheduleTask(TimerTask, long delay)` - Run once after delay
- `scheduleTask(TimerTask, long delay, long period)` - Run repeatedly
- `cancelTask(TimerTask)` - Cancel scheduled task
- `cancelTasks()` - Cancel all tasks

### Database
- `SQLQuery(String connName, String query)` - Execute query
- `SQLQueryAndClose(String connName, String query)` - Query and auto-close
- `SQLBackgroundQuery(String connName, String id, String query)` - Async query

