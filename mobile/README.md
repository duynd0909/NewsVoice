# NewsVoice Mobile App

React Native mobile application for iOS and Android built with Expo.

## Features

- 📱 Native mobile experience for iOS and Android
- 🎧 Audio playback with progress tracking
- 📰 Personalized news feed
- ⚙️ Source management
- 📊 Listening history
- 🔐 User authentication

## Tech Stack

- **Framework**: React Native with Expo
- **Navigation**: React Navigation
- **State Management**: Zustand
- **Audio**: Expo AV
- **Styling**: React Native StyleSheet
- **TypeScript**: Full type safety

## Setup

### Prerequisites

- Node.js 18+
- Expo CLI: `npm install -g expo-cli`
- iOS Simulator (for Mac) or Android Emulator

### Installation

1. Install dependencies:
```bash
npm install
```

2. Configure API URL:
```bash
echo "EXPO_PUBLIC_API_URL=http://localhost:8000" > .env
```

3. Start the development server:
```bash
npm start
```

4. Run on device:
   - iOS: Press `i` in terminal or scan QR code with Expo Go app
   - Android: Press `a` in terminal or scan QR code with Expo Go app

## Project Structure

```
mobile/
├── src/
│   ├── screens/         # App screens
│   ├── components/      # Reusable components
│   ├── navigation/      # Navigation setup
│   ├── services/        # API client
│   ├── store/           # State management
│   └── utils/           # Utilities
├── App.tsx              # Main app component
├── app.json             # Expo configuration
└── package.json
```

## Building for Production

### iOS

```bash
expo build:ios
```

### Android

```bash
expo build:android
```

Or use EAS Build:

```bash
npm install -g eas-cli
eas build --platform ios
eas build --platform android
```

## Development

### Running on Physical Device

1. Install Expo Go app on your device
2. Start the development server: `npm start`
3. Scan the QR code with Expo Go

### Debugging

- Shake device to open developer menu
- Use React Native Debugger
- Enable remote debugging in developer menu

## Configuration

Update `app.json` for:
- App name and slug
- Bundle identifiers
- Icons and splash screens
- Permissions

## API Integration

The mobile app uses the same backend API as the web app. Make sure the backend is running and accessible.

Update `src/services/api.ts` with your backend URL:

```typescript
const API_URL = __DEV__ 
  ? 'http://YOUR_LOCAL_IP:8000'  // For physical device testing
  : 'https://api.newsvoice.com';  // Production
```

For physical device testing, replace `localhost` with your computer's local IP address.

## Notes

- The app uses Expo AV for audio playback
- Authentication tokens are stored securely using AsyncStorage
- Navigation uses React Navigation with stack and tab navigators
- State management is handled with Zustand stores

## Troubleshooting

### Cannot connect to backend

- Ensure backend is running
- Use your computer's local IP instead of `localhost`
- Check firewall settings
- Verify `EXPO_PUBLIC_API_URL` in `.env`

### Audio playback issues

- Check device permissions
- Verify audio file URLs are accessible
- Test with different audio formats

### Build errors

- Clear Expo cache: `expo start -c`
- Delete `node_modules` and reinstall
- Check Expo SDK version compatibility

