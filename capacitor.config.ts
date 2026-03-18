import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.educongo.app',
  appName: 'EduCongo',
  webDir: 'www',
  server: {
    androidScheme: 'http',
    cleartext: true,
    allowNavigation: [
      "192.168.1.15:5000" // ⚠️ Remplacez par votre IP
    ]
  }
};

export default config;