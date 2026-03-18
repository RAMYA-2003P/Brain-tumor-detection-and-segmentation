

import React from "react";
import "./Navbar.css"; // Import the CSS file for styling

function Navbar({ onLogout }) {
  return (
    <nav className="navbar">
      <h2 className="logo">Brain Tumor Detection</h2>
      {/* <button className="logout-button" onClick={onLogout}>
        Close
      </button> */}
    </nav>
  );
}

export default Navbar;





