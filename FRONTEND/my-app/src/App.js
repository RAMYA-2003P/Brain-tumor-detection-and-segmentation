



import React, { useState } from "react";
import axios from "axios";
import jsPDF from "jspdf";
import html2canvas from "html2canvas";
import "./App.css";

function App() {
  const [image, setImage] = useState(null);
  const [uploadedImage, setUploadedImage] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [reportReady, setReportReady] = useState(false);

  const handleLogout = () => {
    setImage(null);
    setUploadedImage(null);
    setResult(null);
    setError(null);
    setReportReady(false);
  };

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const validTypes = ["image/jpeg", "image/png", "image/jpg"];
    if (!validTypes.includes(file.type)) {
      setError("Invalid file format. Please upload a JPEG or PNG image.");
      setImage(null);
      setUploadedImage(null);
      setResult(null);
      return;
    }

    setImage(file);
    setUploadedImage(URL.createObjectURL(file));
    setResult(null);
    setError(null);
    setReportReady(false);
  };

  const handlePredict = async (e) => {
    e.preventDefault();
    if (!image) {
      setError("Please upload an image first.");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append("image", image);

      const response = await axios.post("http://localhost:5000/predict", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      setResult({
        prediction: response.data.prediction,
        confidence: response.data.confidence,
        tumorArea: response.data.tumor_area_cm2,
        tumorLocation: response.data.tumor_location,
        segmentationMask: response.data.segmentation_mask
          ? `data:image/png;base64,${response.data.segmentation_mask}`
          : null,
        description: response.data.description,
        infoUrl: response.data.info_url,
      });
    } catch (err) {
      setError(err.response?.data?.error || "Prediction error occurred");
    } finally {
      setLoading(false);
    }
  };

  const generatePDF = async () => {
    const input = document.getElementById("pdf-report");
    if (!input) return;

    const canvas = await html2canvas(input, { scale: 2 });
    const imgData = canvas.toDataURL("image/png");

    const pdf = new jsPDF("p", "mm", "a4");
    const imgProps = pdf.getImageProperties(imgData);
    const pdfWidth = pdf.internal.pageSize.getWidth();
    const pdfHeight = (imgProps.height * pdfWidth) / imgProps.width;

    pdf.addImage(imgData, "PNG", 0, 0, pdfWidth, pdfHeight);
    pdf.save("Tumor_Report.pdf");
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>NeuroScan AI</h1>
        <p>Upload MRI scan for analysis</p>
      </header>

      <main className="app-main">
        {/* Upload Section */}
        <div className="upload-section">
          <form onSubmit={handlePredict} className="upload-form">
            <div className="file-input-container">
              <input
                type="file"
                id="mri-upload"
                accept="image/*"
                onChange={handleImageChange}
                className="file-input"
              />
              <label htmlFor="mri-upload" className="file-label">
                {image ? "Change MRI Scan" : "Select MRI Scan"}
              </label>
            </div>

            <button type="submit" disabled={loading} className="submit-button">
              {loading ? (
                <>
                  <span className="spinner"></span> Analyzing...
                </>
              ) : (
                "Analyze Scan"
              )}
            </button>
          </form>

          {error && <div className="error-message">{error}</div>}

          {uploadedImage && !result && (
            <div className="upload-preview">
              <h3>Image Preview</h3>
              <img src={uploadedImage} alt="Upload Preview" className="preview-image" />
            </div>
          )}
        </div>

        {/* Result Section */}
        {result && (
          <div className="results-display">
            <div id="report-section">
              <div className="image-comparison">
                <div className="image-column">
                  <h2>Original MRI</h2>
                  <div className="image-container original-image">
                    <img src={uploadedImage} alt="Uploaded MRI" className="mri-image" />
                  </div>
                </div>

                {result.segmentationMask && (
                  <div className="image-column">
                    <h2>Tumor Segmentation</h2>
                    <div className="image-container segmentation-image">
                      <img src={result.segmentationMask} alt="Tumor Segmentation" className="mri-image" />
                    </div>
                    <p className="image-caption">White area represents tumor region</p>
                  </div>
                )}
              </div>

              <div className="analysis-results">
                <h2>Results</h2>
                <div className="result-card primary">
                  <h3>Diagnosis</h3>
                  <div className={result.prediction === "NoTumor" ? "positive" : "negative"}>
                    {result.prediction === "NoTumor"
                      ? "No Tumor Detected"
                      : `${result.prediction} Tumor`}
                  </div>
                  {result.prediction !== "NoTumor" && (
                    <div className="confidence">
                      Confidence: {(result.confidence * 100).toFixed(2)}%
                    </div>
                  )}
                  <p className="description">{result.description}</p>
                </div>

                {result.prediction !== "NoTumor" && (
                  <div className="result-grid">
                    <div className="result-card">
                      <h3>Tumor Size</h3>
                      {result.tumorArea ? `${result.tumorArea} cm²` : "N/A"}
                      <p>Approximate surface area</p>
                    </div>
                  </div>
                )}

                {result.infoUrl && (
                  <div className="more-info">
                    <a
                      href={result.infoUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="info-link"
                    >
                      Learn more about {result.prediction} tumors →
                    </a>
                  </div>
                )}
              </div>
            </div>

            {/* Generate Report Button */}
            <button onClick={() => setReportReady(true)} className="download-button">
              📝 Generate Detailed Report
            </button>
          </div>
        )}

        {/* PDF Report Preview Section */}
        {reportReady && result && (
          <div className="report-preview">
            <div id="pdf-report" className="report-content">
              <h2>Detailed Tumor Report</h2>
              <div className="report-images">
                <div>
                  <h4>Original MRI</h4>
                  <img src={uploadedImage} alt="Original MRI" style={{ width: "300px" }} />
                </div>
                {result.segmentationMask && (
                  <div>
                    <h4>Segmented Tumor</h4>
                    <img src={result.segmentationMask} alt="Segmented" style={{ width: "300px" }} />
                  </div>
                )}
              </div>
              <div className="report-details">
                <p><strong>Prediction:</strong> {result.prediction}</p>
                {result.prediction !== "NoTumor" && (
                  <>
                    <p><strong>Confidence:</strong> {(result.confidence * 100).toFixed(2)}%</p>
                    <p><strong>Tumor Size:</strong> {result.tumorArea} cm²</p>
                  </>
                )}
                <p><strong>Description:</strong> {result.description}</p>
              </div>
            </div>
            <button onClick={generatePDF} className="download-button">
              📄 Download Report as PDF
            </button>
          </div>
        )}
      </main>

      <footer className="app-footer">
        <p>Medical AI Diagnosis</p>
      </footer>
    </div>
  );
}

export default App;



