# general Assistant Plugin

Simple plugin that helps general by showing toast notifications and reminders.

## Features

- Shows toast when general starts
- Validates output after general completes
- Shows success/warning toasts based on checks
- Session summary at end

## How It Works

1. **Before general**: Shows monitoring toast
2. **After general**: Checks for Self-Review and Deliverables
3. **Session End**: Shows completion toast

## Installation

Already installed at `.opencode/plugins/coder-verification/`

Restart OpenCode to load.

## Toast Notifications

### When general Starts
```
🤖 general Assistant
Monitoring general work - checks will be validated
```

### When All Checks Pass
```
✅ general Checks Passed
All validation checks completed successfully
```

### When Checks Need Attention
```
⚠️ general Validation
Some checks need attention - see console
```

## License

MIT
