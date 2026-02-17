# CodeRefine 

CodeRefine is an AI-powered code review and optimization platform that combines Generative AI, blockchain-based code integrity verification, and a real-time dashboard to help developers write better, safer, and verifiable code.

## 🔹 Features

AI Code Review & Optimization

Detects bugs, performance issues, and best-practice violations.

Suggests optimized, clean, and secure code using AI.

Blockchain-Based Code Integrity

Generates a SHA-256 hash for each code update.

Stores immutable code records on the Sepolia Ethereum testnet.

Allows verification of code authenticity and tamper-proof history.

Dashboard Interface

Load code directly from GitHub repositories.

Dual editor view: Original vs Optimized code.

Push optimized code back to GitHub.

Connect with GitHub and MetaMask wallet.

Multi-language Support

Python, JavaScript, TypeScript, Java, C/C++, Go, Rust, PHP, and more.

## 🔹 Tech Stack

Frontend: HTML, Tailwind CSS, Monaco Editor, JavaScript

Backend: Python, FastAPI

Blockchain: Solidity, Foundry (deploys to Sepolia testnet)

AI: Groq Llama 3.3 70B (Code Review & Rewrite)

Deployment Tools: Vercel/Netlify optional for frontend hosting

## 🔹 Getting Started (Local)
1. Clone the repository
git clone https://github.com/Nithin315/CodeRefine.git
cd CodeRefine

2. Setup Python environment
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows
pip install -r requirements.txt

3. Run FastAPI Backend
uvicorn main:app --reload


Backend will run at: http://127.0.0.1:8000

API endpoints for GitHub OAuth, file management, AI review, and blockchain interactions.

4. Run Frontend

Open dashboard.html in a browser (or serve via VSCode Live Server / Python HTTP server).

Connect to MetaMask for blockchain transactions.

5. Blockchain (Sepolia)

Deploy CodeIntegrityRegistry.sol to Sepolia testnet using Foundry.

Update the contractAddress in dashboard.html/blockchain.js with the deployed contract address.

## 🔹 Usage

Enter GitHub repository URL and pull code files.

Load a file into the editor.

Click Detect Issues to analyze code.

Click Optimize Code to rewrite code using AI.

Click Generate Verifiable Code Integrity Record to store the hash on Sepolia blockchain.

Push optimized code back to GitHub.

## 🔹 Folder Structure
```
CodeRefine/
├─ codeREfine/          # Solidity smart contracts
├─ dashboard.html        # Main dashboard UI
├─ index.html            # Landing page
├─ login.html            # Login page
├─ signup.html           # Signup page
├─ script.js             # Frontend blockchain + API logic
├─ auth.js               # GitHub & authentication logic
├─ auth.py               # Backend auth handlers
├─ github_manager.py     # GitHub API interactions
├─ main.py               # FastAPI backend
├─ store.py              # Blockchain storage logic
├─ venv/                 # Python virtual environment
├─ package.json          # Node dependencies
└─ README.md             # Project documentation
```
## 🔹 Notes

The blockchain integration runs on Sepolia testnet for hackathon demonstration.

Ensure MetaMask is installed and connected to Sepolia for transactions.

AI code analysis uses Groq Llama 3.3 70B APIs; an API key may be required.

## 🔹 License

MIT License © Nithin Pulapa
