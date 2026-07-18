# React Infinite Loop Fixes

## Issues Fixed

### 1. WebSocket Hook Infinite Loop
**Problem**: The `options` object was being recreated on every render, causing the `connect` function to be recreated, which triggered the `useEffect` infinitely.

**Solution** (`frontend/src/hooks/useWebSocket.ts`):
- Store callback functions in `useRef` instead of using them directly
- Update refs when callbacks change (doesn't trigger re-render)
- Remove `options` from `connect` dependency array
- Only depend on `conversationId` for reconnection

### 2. App.tsx - setMessages Loop
**Problem**: Including Zustand store setters (`setMessages`, `setCurrentUser`) in `useEffect` dependency arrays caused infinite loops.

**Solution** (`frontend/src/App.tsx`):
- Removed Zustand store setters from dependency arrays
- Zustand store actions are stable and don't need to be in dependencies
- Added ESLint disable comments to document the intentional omission

### 3. WebSocket Effect Dependencies
**Problem**: Including `connect` and `disconnect` in useEffect dependencies caused unnecessary re-runs.

**Solution** (`frontend/src/hooks/useWebSocket.ts`):
- Only include `conversationId` in the dependency array
- `connect` and `disconnect` are stable via `useCallback`
- Effect only runs when conversation actually changes

## Files Modified

1. `frontend/src/hooks/useWebSocket.ts` - Fixed callback handling and dependencies
2. `frontend/src/App.tsx` - Fixed useEffect dependency arrays
3. `run.sh` - Added automatic port killing functionality

## How It Works Now

### WebSocket Connection
1. Only reconnects when `conversationId` changes (expected behavior)
2. Callbacks are stable via refs, updating without re-renders
3. No infinite loops

### Message Updates
1. Messages update when `conversationMessages` changes from React Query
2. Store actions don't trigger re-renders
3. Clean, predictable updates

## Testing

Run the app:
```bash
./run.sh
```

Expected behavior:
- ✅ No infinite loop errors in console
- ✅ WebSocket connects once per conversation
- ✅ Messages load and display correctly
- ✅ Real-time updates work smoothly
- ✅ No excessive re-renders

## React Best Practices Applied

1. **Stable References**: Use `useCallback` for functions that don't change
2. **Ref Pattern**: Store callbacks in refs when they need to be accessed but shouldn't trigger effects
3. **Minimal Dependencies**: Only include truly reactive values in dependency arrays
4. **ESLint Overrides**: Document intentional omissions with comments
5. **Separation of Concerns**: State management (Zustand) separated from component logic

## Future Improvements

- Add React.memo to components to prevent unnecessary re-renders
- Implement error boundaries for better error handling
- Add loading states for async operations
- Add reconnection backoff strategy for WebSocket



