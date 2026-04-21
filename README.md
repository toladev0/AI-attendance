# AI Attendance System

## About

This is an AI-powered attendance system. The system uses facial recognition technology to automatically mark student attendance through a web-based interface built with Streamlit.

## Features

- **Facial Recognition**: Uses DeepFace library for accurate face detection and recognition
- **Real-time Camera Integration**: Live video feed for attendance marking
- **Student Registration**: Add new students with their photos
- **Attendance Tracking**: Mark and view daily attendance records
- **Data Export**: Export attendance data to Excel format
- **Database Integration**: SQLite database for storing student and attendance information
- **User-friendly Interface**: Streamlit-based web application

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/toladev0/AI-attendance.git
   cd "AI attendance"
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

## Usage

1. **Access the Application**: Open your browser to the URL provided by Streamlit (usually `http://localhost:8501`)

2. **Register Students**:
   - Go to the "Register Student" page
   - Enter student details (ID, name)
   - Capture or upload a photo

3. **Mark Attendance**:
   - Go to the "Camera" page
   - Allow camera access
   - The system will automatically detect and recognize faces
   - Attendance is marked in real-time

4. **View Attendance**:
   - Check the "View Attendance" page for today's records
   - View student lists and attendance history

5. **Export Data**:
   - Use the "Export Data" page to download attendance records as Excel files

## Requirements

- Python 3.8+
- Webcam/camera access
- Internet connection for initial setup (DeepFace may download models)

## Dependencies

- streamlit: Web application framework
- opencv-python: Computer vision library
- deepface: Facial recognition library
- tensorflow/keras: Machine learning frameworks
- pandas: Data manipulation
- numpy: Numerical computing
- Pillow: Image processing
- openpyxl: Excel file handling

## Project Structure

```
AI attendance/
├── app.py              # Main Streamlit application
├── database.py         # Database operations (SQLite)
├── recognition.py      # Facial recognition functions
├── export.py           # Data export functionality
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── known_faces/        # Directory for stored student face images
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is developed for educational purposes at RUPP-ITE-CG.

## Support

For issues or questions, please contact the development team.
