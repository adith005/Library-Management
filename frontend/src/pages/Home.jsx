import { useState, useEffect } from 'react';
import api from '../api/axios';
import BookCard from '../components/BookCard';
import { Search } from 'lucide-react';

export default function Home() {
  const [books, setBooks] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');

  const fetchBooks = async (query = '') => {
    try {
      setLoading(true);
      const response = await api.get(`/books/?search=${query}`);
      // The API uses pagination, so it returns { results: [...] }
      setBooks(response.data.results || []);
    } catch (err) {
      console.error('Failed to fetch books', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBooks();
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    fetchBooks(search);
  };

  const handleBorrow = async (bookId) => {
    try {
      await api.post(`/borrow/${bookId}/`);
      setMessage('Book borrowed successfully!');
      fetchBooks(search); // Refresh list
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      const errorMsg = err.response?.data?.error || 'Failed to borrow book';
      setMessage(`Error: ${errorMsg}`);
      setTimeout(() => setMessage(''), 5000);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900">Available Books</h1>
        <form onSubmit={handleSearch} className="flex space-x-2">
          <div className="relative">
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <Search className="h-5 w-5 text-gray-400" />
            </div>
            <input
              type="text"
              className="block w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md leading-5 bg-white placeholder-gray-500 focus:outline-none focus:placeholder-gray-400 focus:ring-1 focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
              placeholder="Search books..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <button
            type="submit"
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-blue-600 hover:bg-blue-700"
          >
            Search
          </button>
        </form>
      </div>

      {message && (
        <div className={`p-4 rounded-md ${message.startsWith('Error') ? 'bg-red-50 text-red-700' : 'bg-green-50 text-green-700'}`}>
          {message}
        </div>
      )}

      {loading ? (
        <div className="text-center py-10">Loading books...</div>
      ) : (
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {books.length > 0 ? (
            books.map((book) => (
              <BookCard key={book.id} book={book} onBorrow={handleBorrow} />
            ))
          ) : (
            <div className="col-span-full text-center py-10 text-gray-500">No books found.</div>
          )}
        </div>
      )}
    </div>
  );
}
