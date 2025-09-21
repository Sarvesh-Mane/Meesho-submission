FROM nginx:alpine

# Copy test file directly
COPY public/test.html /usr/share/nginx/html/test.html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port
EXPOSE 3000

# Start nginx
CMD ["nginx", "-g", "daemon off;"]
