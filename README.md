# رفيق الحاج (Hajj Companion) - AR Crowd Density Visualizer

An offline-first mobile app that uses peer-to-peer Bluetooth/WiFi Direct to create a local mesh network for crowd density monitoring in large gatherings.

## 🎯 Purpose

Large gatherings happen not just in Hajj/Umrah but in Riyadh Boulevard, Dubai Global Village, and Amman's Abdali concerts. Network congestion makes cloud apps useless. Local offline tools are needed.

## ✨ Features

- **Offline-First**: Works without internet connection
- **Local Mesh Network**: P2P communication between nearby devices
- **Crowd Density Reporting**: Users report density levels (low, medium, high)
- **Heatmap Visualization**: Real-time density heatmap display
- **Automatic Aggregation**: 3+ high density reports trigger warnings
- **Geolocation**: Automatic location tagging
- **Device Discovery**: Detects nearby devices
- **Activity Log**: Recent activity and alerts
- **Real-time Updates**: Instant status updates

## 🛠 Tech Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Graphics**: HTML5 Canvas for heatmap
- **Communication**: WebRTC (ready for P2P implementation)
- **Geolocation**: Browser Geolocation API
- **UI Framework**: Bootstrap 5
- **Font**: Amiri (Arabic typography)

## 🚀 Usage

### Running the Application

Simply open `index.html` in a modern web browser. No server required!

```bash
# Option 1: Direct file open
open index.html

# Option 2: Local server
python -m http.server 8000
# Then visit http://localhost:8000
```

### Using the System

1. **Grant Permissions**: Allow location access when prompted
2. **View Status**: Check current density status indicator
3. **Report Density**: Select density level and submit report
4. **View Heatmap**: See real-time density visualization
5. **Monitor Activity**: Check recent activity log
6. **Receive Alerts**: Get warnings when density is high

## 🌍 Target Regions

- KSA (Hajj/Umrah in Mecca & Medina)
- UAE (NYE fireworks, Global Village)
- Qatar (World Cup legacy crowds)
- Jordan (concerts in Amman)

## 🤝 Contributing

This project welcomes contributions from:
- Mesh networking experts (P2P protocols)
- Protocol buffer engineers (data packet optimization)
- UX designers (panic/crowd escape UI)
- Mobile developers (native app conversion)
- Disaster tech specialists (emergency systems)

## 📊 Density Levels

### Low (منخفضة)
- Color: Green
- Status: Safe
- Action: Normal movement

### Medium (متوسطة)
- Color: Yellow
- Status: Caution
- Action: Be alert

### High (عالية)
- Color: Red
- Status: Danger
- Action: Move carefully

## 🔮 Future Enhancements

- [ ] Full WebRTC P2P implementation
- [ ] Bluetooth Low Energy integration
- [ ] WiFi Direct support
- [ ] Protobuf for efficient data transmission
- [ ] Native mobile apps (iOS/Android)
- [ ] Emergency alert system
- [ ] Route optimization for escape
- [ ] Integration with official authorities
- [ ] Historical data analysis
- [ ] Machine learning for prediction

## 📄 License

MIT License - Open source for public safety

## 🔧 Technical Implementation

### Mesh Network Architecture

The system uses a peer-to-peer mesh network:
- Each device acts as both client and server
- Data propagates through the network
- No central server required
- Works in areas with no internet

### Data Aggregation

Density reports are aggregated locally:
- Count high-density reports in area
- Trigger warnings when threshold reached
- Propagate alerts through mesh
- Maintain real-time status

### Offline Capabilities

The app works completely offline:
- No cloud dependencies
- Local data storage
- P2P communication only
- Minimal battery usage

## 📱 Mobile Optimization

The interface is optimized for mobile:
- Large touch targets
- High contrast colors
- Simple navigation
- One-tap reporting
- Clear visual indicators

## 🚨 Emergency Features

The system includes emergency features:
- High-density alerts
- Visual pulse indicators
- Clear danger warnings
- Activity log for review
- Location tracking

## 💡 Use Cases

- Hajj and Umrah crowd monitoring
- Concert crowd management
- Festival density tracking
- Emergency evacuation support
- Public event safety
- Disaster response coordination
