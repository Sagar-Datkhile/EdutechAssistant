import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

// Mock users database (stored in localStorage)
const getUsers = () => {
  const users = localStorage.getItem('exam_users');
  return users ? JSON.parse(users) : [
    // Default admin user
    {
      id: 1,
      username: 'admin',
      email: 'admin@example.com',
      password: 'admin123',
      role: 'admin',
      isOnline: false,
      createdAt: new Date().toISOString()
    },
    // Default student user for testing
    {
      id: 2,
      username: 'student',
      email: 'student@example.com',
      password: 'student123',
      role: 'student',
      isOnline: false,
      createdAt: new Date().toISOString()
    }
  ];
};

const saveUsers = (users) => {
  localStorage.setItem('exam_users', JSON.stringify(users));
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is logged in
    const currentUser = localStorage.getItem('current_user');
    if (currentUser) {
      const userData = JSON.parse(currentUser);
      setUser(userData);
      
      // Update user online status
      const users = getUsers();
      const updatedUsers = users.map(u => 
        u.id === userData.id ? { ...u, isOnline: true } : u
      );
      saveUsers(updatedUsers);
    }
    setLoading(false);
  }, []);

  const register = async (userData) => {
    try {
      console.log('Attempting registration with data:', userData);
      
      // Get existing users
      const users = getUsers();
      
      // Check if username or email already exists
      const existingUser = users.find(u => 
        u.username === userData.username || u.email === userData.email
      );
      
      if (existingUser) {
        const error = existingUser.username === userData.username 
          ? 'Username already exists' 
          : 'Email already exists';
        console.error('Registration error:', error);
        return { success: false, error };
      }
      
      // Create new user
      const newUser = {
        id: users.length + 1,
        username: userData.username,
        email: userData.email,
        password: userData.password, // In real app, this would be hashed
        role: userData.role,
        isOnline: false,
        createdAt: new Date().toISOString()
      };
      
      // Save to localStorage
      users.push(newUser);
      saveUsers(users);
      
      console.log('Registration successful:', newUser);
      return { 
        success: true, 
        data: { 
          message: 'User registered successfully',
          user: { ...newUser, password: undefined } // Don't return password
        }
      };
      
    } catch (error) {
      console.error('Registration error:', error);
      return { 
        success: false, 
        error: 'Registration failed: ' + error.message 
      };
    }
  };

  const login = async (credentials) => {
    try {
      console.log('Attempting login with credentials:', { 
        username: credentials.username, 
        password: '***' 
      });
      
      // Get users from localStorage
      const users = getUsers();
      
      // Find user
      const foundUser = users.find(u => 
        u.username === credentials.username && u.password === credentials.password
      );
      
      if (!foundUser) {
        console.error('Login failed: Invalid credentials');
        return { 
          success: false, 
          error: 'Invalid username or password' 
        };
      }
      
      // Update user online status
      const updatedUsers = users.map(u => 
        u.id === foundUser.id ? { ...u, isOnline: true } : u
      );
      saveUsers(updatedUsers);
      
      // Set current user (without password)
      const userWithoutPassword = { ...foundUser, password: undefined };
      setUser(userWithoutPassword);
      localStorage.setItem('current_user', JSON.stringify(userWithoutPassword));
      
      console.log('Login successful:', userWithoutPassword);
      return { success: true };
      
    } catch (error) {
      console.error('Login error:', error);
      return { 
        success: false, 
        error: 'Login failed: ' + error.message 
      };
    }
  };

  const logout = async () => {
    try {
      if (user) {
        // Update user offline status
        const users = getUsers();
        const updatedUsers = users.map(u => 
          u.id === user.id ? { ...u, isOnline: false } : u
        );
        saveUsers(updatedUsers);
      }
      
      // Clear current user
      localStorage.removeItem('current_user');
      setUser(null);
      
      console.log('Logout successful');
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const getOnlineStudents = () => {
    const users = getUsers();
    return users.filter(u => u.role === 'student' && u.isOnline);
  };

  const getAllUsers = () => {
    return getUsers().map(u => ({ ...u, password: undefined }));
  };

  const value = {
    user,
    login,
    register,
    logout,
    loading,
    isAuthenticated: !!user,
    isAdmin: user?.role === 'admin',
    isStudent: user?.role === 'student',
    getOnlineStudents,
    getAllUsers
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};