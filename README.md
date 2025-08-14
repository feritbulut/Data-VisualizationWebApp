# Data Visualization - CS50 Final Project

#### Video Demo: https://www.youtube.com/watch?v=JEipfI2nQZI

---

## 📌 Description

**Data Visualization** is an interactive web application that allows users to upload their own data files and create different types of charts.
This project was developed as part of the **CS50 Final Project** and offers an all-in-one platform for data uploading, visualization, and exporting.

Users can upload `.csv`, `.xls`, or `.xlsx` files to the system, then choose from various chart types such as **Bar**, **Line**, **Pie**, **Scatter**, and **Histogram** to visualize their data. Generated charts can be downloaded in both **PNG** and **PDF** formats.

The purpose of this project is to provide a practical solution for quickly and clearly analyzing datasets.

---

## ⚙️ Features

* **File Upload**: Supports `.csv`, `.xls`, and `.xlsx` formats.
* **Automatic Data Analysis**: Automatically detects the number of numeric and categorical columns.
* **5 Chart Types Supported**:
  * 📊 **Bar Chart**
  * 📈 **Line Chart**
  * 🥧 **Pie Chart**
  * 🔹 **Scatter Plot**
  * 📋 **Histogram**
* **Chart Download**: Export charts as PNG or PDF.
* **Modern and Interactive UI**: Built with HTML, CSS, and JavaScript.
* **Responsive Design**: Works on mobile, tablet, and desktop.
* **Server-Side Processing**: Uses Python, Flask, Pandas, Matplotlib, and Seaborn for data processing and visualization.

---

## 🗂 Project Structure

```
.
├── templates/
│   └── index.html
├── uploads/
├── app.py
└── README.md
```

---

## 📄 File Descriptions

### **index.html**

* Contains the user interface.
* Designed with modern CSS for an intuitive experience in file upload, chart selection, and download.
* JavaScript handles:

  * Enabling/disabling the upload button
  * Displaying file info after upload
  * Sending chart generation requests to the backend
  * Download button functionality

### **app.py**

* Manages server-side logic using **Flask**.
* Main tasks:

  1. File upload (`/upload` route)
  2. Chart generation (`/generate_chart` route)
  3. Chart download (`/download/<format_type>` route)
* Uses **Pandas** for data loading and processing.
* Uses **Matplotlib** and **Seaborn** for visualization.
* Uses **Tempfile** for temporary storage during downloads.

---

## 📊 How It Works

1. **File Upload**:

   * The user selects a file and clicks "Upload."
   * The backend saves the file to `uploads/`.
   * Pandas loads the file and extracts column details.

2. **Chart Selection**:

   * The user chooses a chart type.
   * The backend generates the chart using the appropriate visualization function.
   * The chart is sent back to the frontend in Base64 format.

3. **Chart Download**:

   * The user clicks the PNG or PDF download button.
   * The backend creates a temporary file with the chart and sends it to the browser.

---

## 🛠 Technologies Used

* **Frontend**:
  * HTML5, CSS3
  * JavaScript

* **Backend**:
  * Python 3
  * Flask
  * Pandas
  * Matplotlib
  * Seaborn
  * NumPy

* **Others**:

  * Werkzeug (secure file saving)
  * Tempfile (temporary file handling)

---

## 🎯 Design Choices

* **Matplotlib + Seaborn**: Used together to combine detailed customization with visually appealing charts.
* **Base64 Image Transfer**: Speeds up chart rendering in the browser without creating permanent files.
* **Tempfile for Downloads**: Avoids storing unnecessary files on the server.


---

## Author

**Ferit BULUT**
CS50 Final Project – 2025
