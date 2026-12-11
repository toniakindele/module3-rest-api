import { useState, useEffect } from "react";
import IdeaForm from "./components/IdeaForm.jsx";
import IdeaList from "./components/IdeaList.jsx";
import IdeaSummary from "./components/IdeaSummary.jsx";

export default function App() {
  const [ideas, setIdeas] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isReadError, setIsReadError] = useState(false);

  const API_URL = "http://localhost:8080/api/ideas";

  useEffect(() => {
    const controller = new AbortController();
    fetchInitialIdeas(controller.signal);

    return () => {
      controller.abort();
    };
  }, []);

  const fetchInitialIdeas = async (signal) => {
    setIsLoading(true);
    setError(null);
    setIsReadError(false);

    try {
      const response = await fetch(API_URL, { signal });
      if (!response.ok) {
        throw new Error("Failed to read initial ideas from the server.");
      }
      const serverIdeas = await response.json();
      setIdeas(serverIdeas);
    } catch (err) {
      if (err.name === "AbortError" || signal?.aborted) {
        return;
      }
      setError(err.message || "Failed to fetch ideas.");
      setIsReadError(true);
    } finally {
      if (!signal?.aborted) {
        setIsLoading(false);
      }
    }
  };

  const handleManualRetry = () => {
    fetchInitialIdeas();
  };

  const handleAddIdea = async (newIdea) => {
    setError(null);
    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: newIdea.title,
          category: newIdea.category,
        }),
      });

      if (!response.ok) {
        if (response.status === 400 || response.status === 422) {
          return { ok: false, message: "Please check your input." };
        }
        throw new Error("Request failed");
      }

      const createdIdea = await response.json();
      setIdeas((prevIdeas) => [...prevIdeas, createdIdea]);
      return { ok: true, message: "Idea saved successfully!" };
    } catch (err) {
      return { ok: false, message: "Unable to connect to the server." };
    }
  };

  const handleDeleteIdea = async (id) => {
    setError(null);
    try {
      const response = await fetch(`${API_URL}/${id}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        const serverMessage = errorData.detail || errorData.message;
        throw new Error(serverMessage || "Could not delete idea from server.");
      }

      setIdeas((prevIdeas) => prevIdeas.filter((idea) => idea.id !== id));
    } catch (err) {
      setError(err.message || "Failed to delete idea.");
    }
  };

  return (
    <div style={{ maxWidth: "700px", margin: "40px auto", padding: "0 20px", fontFamily: "sans-serif" }}>
      <h1>Toni's Campus Idea Board</h1>

      {error && (
        <div
          style={{
            color: "#b91c1c",
            backgroundColor: "#fee2e2",
            padding: "12px",
            borderRadius: "4px",
            border: "1px solid #fca5a5",
            marginBottom: "20px",
          }}
        >
          <strong>Error:</strong> {error}
        </div>
      )}

      <IdeaForm onAddIdea={handleAddIdea} />

      <hr style={{ margin: "30px 0", border: "0", borderTop: "1px solid #ccc" }} />

      <IdeaSummary ideas={ideas} />

      {isLoading ? (
        <p style={{ color: "#666", fontStyle: "italic" }}>Loading ideas…</p>
      ) : isReadError ? (
        <div style={{ textAlign: "center", padding: "20px", border: "1px dashed #ccc", borderRadius: "6px" }}>
          <p style={{ color: "#666" }}>Error: Server failed, cannot display list. Please "Retry Loading".</p>
          <button
            onClick={handleManualRetry}
            style={{
              padding: "10px 20px",
              backgroundColor: "#4b5563",
              color: "white",
              border: "none",
              borderRadius: "4px",
              cursor: "pointer",
              fontWeight: "bold",
            }}
          >
            Retry Loading
          </button>
        </div>
      ) : ideas.length === 0 ? (
        <p style={{ color: "#666" }}>No ideas yet. Please submit an idea.</p>
      ) : (
        <IdeaList ideas={ideas} onDeleteIdea={handleDeleteIdea} />
      )}
    </div>
  );
}
