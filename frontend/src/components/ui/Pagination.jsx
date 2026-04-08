import Button from './Button';
import './Pagination.css';

function Pagination({ page = 1, totalPages = 1, onPageChange }) {
  return (
    <div className="pagination">
      <Button variant="secondary" size="sm" onClick={() => onPageChange?.(page - 1)} disabled={page <= 1}>
        Prev
      </Button>
      <span className="pagination-text">
        Page {page} of {totalPages}
      </span>
      <Button
        variant="secondary"
        size="sm"
        onClick={() => onPageChange?.(page + 1)}
        disabled={page >= totalPages}
      >
        Next
      </Button>
    </div>
  );
}

export default Pagination;
