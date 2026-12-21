interface Props {
  isRecording: boolean;
  isBusy: boolean;
  onClick: () => void;
}

export default function TalkButton({ isRecording, isBusy, onClick }: Props) {
  let label = "Tap to speak";
  if (isRecording) label = "Listening. Tap to send";
  if (isBusy) label = "Thinking…";

  return (
    <button
      className={`talk ${isRecording ? "recording" : ""} ${isBusy ? "busy" : ""}`}
      onClick={onClick}
      disabled={isBusy}
    >
      <span className="wave" aria-hidden="true">
        <i /><i /><i /><i /><i />
      </span>
      {label}
    </button>
  );
}
