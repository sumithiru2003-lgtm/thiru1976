#!/bin/bash
# stop.sh — Stop ONLY the services started by start.sh (uses .pids file)
# IMPORTANT: Only kills PIDs recorded in .pids — never uses pkill/killall
# which could accidentally kill other processes (e.g., other development servers).

echo "Stopping Cleveland-Cliffs Order Hold Enrichment services..."

if [ -f .pids ]; then
    while IFS= read -r pid; do
        if [ -n "$pid" ]; then
            if kill -0 "$pid" 2>/dev/null; then
                echo "  Stopping PID $pid..."
                # Try graceful shutdown first
                kill -TERM "$pid" 2>/dev/null
                
                # Wait up to 5 seconds for graceful shutdown
                for i in {1..10}; do
                    if ! kill -0 "$pid" 2>/dev/null; then
                        echo "  ✓ PID $pid stopped"
                        break
                    fi
                    sleep 0.5
                done
                
                # Force kill if still running
                if kill -0 "$pid" 2>/dev/null; then
                    echo "  Force stopping PID $pid..."
                    kill -KILL "$pid" 2>/dev/null || true
                    echo "  ✓ PID $pid stopped (forced)"
                fi
            else
                echo "  ✓ PID $pid already stopped"
            fi
        fi
    done < .pids
    
    rm -f .pids
    echo ""
    echo "All services stopped successfully"
else
    echo "No .pids file found — services may not be running or were stopped already"
    echo "If services are still running, you may need to stop them manually"
fi
