





import React, { useState } from "react";
import "./LoginPage.css";

function LoginPage({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errorMessage, setErrorMessage] = useState("");
  const [isRegistering, setIsRegistering] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMessage("");

    const endpoint = isRegistering ? "register" : "login";

    try {
      const response = await fetch(`http://localhost:5001/${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || "Something went wrong");
      }

      if (isRegistering) {
        alert("Registration successful! You can now log in.");
        setIsRegistering(false);
      } else {
        onLogin(); // Login successful
      }
    } catch (err) {
      setErrorMessage(err.message);
    }
  };

  return (
    <div className="login-container">
      {/* Left Side: Login/Registration Form */}
      <div className="login-card">
        <h1 className="login-title">{isRegistering ? "Register" : "Login"}</h1>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Email:</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="form-input"
            />
          </div>
          <div className="form-group">
            <label>Password:</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="form-input"
            />
          </div>
          <button type="submit" className="login-button">
            {isRegistering ? "Register" : "Login"}
          </button>
        </form>
        {errorMessage && <p className="error-message">{errorMessage}</p>}
        <p className="toggle-text">
          {isRegistering
            ? "Already have an account?"
            : "Don't have an account?"}{" "}
          <button
            className="toggle-button"
            type="button"
            onClick={() => setIsRegistering(!isRegistering)}
          >
            {isRegistering ? "Login" : "Register"}
          </button>
        </p>
      </div>

      {/* Right Side: Brain Tumor Information & Images */}
      <div className="info-section">
        <h2>About Brain Tumors</h2>
        <p>
          Brain tumors are abnormal growths of cells in the brain. Some tumors
          are cancerous (malignant), while others are non-cancerous (benign).
          Early detection is key to effective treatment.
        </p>
        <img
          src="https://www.medtronic.com/content/dam/medtronic-com/global/unique-images/brain-tumor-illustration.jpg"
          alt="Brain Tumor"
          className="brain-image"
        />
      </div>
    </div>
  );
}

export default LoginPage;
