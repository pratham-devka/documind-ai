import { useRef } from "react";

const MAX_MB = 20;

export default function FileUpload({ onUpload, onError, disabled }) {
  const inputRef = useRef(null);

  function handleChange(event) {
    const file = event.target.files[0];
    event.target.value = ""; // lets you pick the same file again later
    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      onError("Only PDF files are allowed.");
      return;
    }
    if (file.size > MAX_MB * 1024 * 1024) {
      onError(`File too large. Maximum is ${MAX_MB} MB.`);
      return;
    }
    onUpload(file);
  }

  return (
    <>
      <input
        ref={inputRef}
        type="file"
        accept="application/pdf,.pdf"
        onChange={handleChange}
        hidden
      />
      <button
        type="button"
        className="btn btn-primary btn-block"
        onClick={() => inputRef.current.click()}
        disabled={disabled}
      >
        {disabled ? "Uploading…" : "+ Upload PDF"}
      </button>
    </>
  );
}