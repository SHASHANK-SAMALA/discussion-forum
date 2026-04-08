import './VoteButton.css';

function VoteButton({ score = 0, onUpvote, onDownvote, onScoreClick }) {
  return (
    <div className="vote-wrap">
      <button className="vote-btn" onClick={onUpvote}>
        ▲
      </button>
      {onScoreClick ? (
        <button className="vote-score-btn" onClick={onScoreClick}>{score}</button>
      ) : (
        <span className="vote-count">{score}</span>
      )}
      <button className="vote-btn" onClick={onDownvote}>
        ▼
      </button>
    </div>
  );
}

export default VoteButton;
