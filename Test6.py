import streamlit as st
import numpy as np
from PIL import Image
import math
import time
import io

# Try to import OpenCV, but make it optional
try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False

# Try to import additional libraries for advanced features
try:
    from PIL import ImageFilter, ImageEnhance
    from scipy import ndimage
    import scipy.ndimage as ndi
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

# Simple and clean CSS with dynamic background
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Roboto:wght@300;400;500;700&family=Source+Sans+Pro:wght@300;400;600;700&display=swap');
    
    /* Blurred static background */
    .stApp {
        font-family: 'Inter', 'Roboto', 'Source Sans Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        background: 
            radial-gradient(circle at 20% 80%, rgba(120, 119, 198, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(255, 119, 198, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 40% 40%, rgba(120, 219, 255, 0.3) 0%, transparent 50%),
            linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        background-attachment: fixed;
        filter: blur(0.5px);
        min-height: 100vh;
        position: relative;
    }
    
    .stApp::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        z-index: -1;
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Main container */
    .main .block-container {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.3);
        color: #2c3e50;
        position: relative;
        z-index: 1;
    }
    
    /* Ensure all text in main container is visible */
    .main .block-container * {
        color: inherit;
    }
    
    /* Override Streamlit default text colors */
    .stMarkdown p, .stMarkdown li, .stMarkdown span {
        color: #2c3e50 !important;
    }
    
    /* Sidebar */
    .css-1d391kg, .css-1lcbmhc {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 15px;
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        color: #2c3e50;
        position: relative;
        z-index: 1;
    }
    
    /* Sidebar text */
    .css-1d391kg .stMarkdown, .css-1lcbmhc .stMarkdown {
        color: #2c3e50;
    }
    
    /* Sidebar headers */
    .css-1d391kg h1, .css-1d391kg h2, .css-1d391kg h3,
    .css-1lcbmhc h1, .css-1lcbmhc h2, .css-1lcbmhc h3 {
        color: #2c3e50;
    }
    
    /* Headers */
    h1 { color: #2c3e50; font-weight: 700; text-align: center; }
    h2, h3 { color: #2c3e50; font-weight: 600; }
    h4 { color: #34495e; font-weight: 500; }
    
    /* General text */
    p, li, span { color: #2c3e50; }
    .stMarkdown { color: #2c3e50; }
    
    /* Buttons */
    .stButton>button {
        background: #3498db;
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton>button:hover {
        background: #2980b9;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(52, 152, 219, 0.3);
    }
    
    /* Cards */
    .card {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
        margin: 1rem 0;
        border-left: 4px solid #3498db;
        border: 1px solid rgba(255, 255, 255, 0.3);
        backdrop-filter: blur(15px);
        color: #2c3e50;
    }
    
    .card h3, .card h4, .card p, .card li {
        color: #2c3e50 !important;
    }
    
    .team-card {
        background: rgba(255, 255, 255, 0.85);
        border-radius: 20px;
        padding: 2rem;
        text-align: center;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
        margin: 1rem;
        border: 1px solid rgba(255, 255, 255, 0.3);
        backdrop-filter: blur(20px);
        transition: transform 0.3s ease;
    }
    
    .team-card:hover {
        transform: translateY(-5px);
    }
    
    .team-avatar {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        background: linear-gradient(135deg, #3498db, #2ecc71);
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 1rem;
        font-size: 2rem;
        color: white;
        font-weight: bold;
    }
    
    /* Matrix display */
    .matrix-container {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        border: 2px solid #e9ecef;
        margin: 1rem 0;
    }
    
    /* Image containers */
    .image-box {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 15px;
        padding: 1rem;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
        margin: 0.5rem 0;
        border: 1px solid rgba(255, 255, 255, 0.3);
        backdrop-filter: blur(15px);
        color: #2c3e50;
    }
    
    /* Form elements */
    .stSelectbox label, .stSlider label, .stFileUploader label {
        color: #2c3e50 !important;
        font-weight: 500;
    }
    
    /* Tab labels */
    .stTabs [data-baseweb="tab-list"] button {
        color: #2c3e50 !important;
    }
    
    /* Success/Info/Warning messages */
    .stSuccess, .stInfo, .stWarning {
        color: #2c3e50 !important;
    }
    
    /* File uploader text */
    .stFileUploader > div > div > div {
        color: #2c3e50 !important;
    }
    
    /* Sidebar toggle functionality */
    .sidebar-hidden .css-1d391kg {
        display: none !important;
    }
    
    .sidebar-hidden .css-1lcbmhc {
        display: none !important;
    }
    
    .sidebar-hidden .main .block-container {
        margin-left: 0 !important;
        max-width: 100% !important;
    }
    
    /* Toggle button styling */
    .sidebar-toggle {
        position: fixed;
        top: 1rem;
        left: 1rem;
        z-index: 999;
        background: #3498db;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        cursor: pointer;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .sidebar-toggle:hover {
        background: #2980b9;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# Enhanced transformation matrix functions
def get_transformation_matrix(transformation_type, **params):
    """Generate transformation matrix with improved precision and center-based operations"""
    if transformation_type == "Translation":
        tx = params.get('tx', 0)
        ty = params.get('ty', 0)
        matrix = np.array([[1, 0, tx], [0, 1, ty], [0, 0, 1]], dtype=np.float64)
        
    elif transformation_type == "Scaling":
        sx = params.get('sx', 1.0)
        sy = params.get('sy', 1.0)
        cx = params.get('center_x', 0)
        cy = params.get('center_y', 0)
        # Scale around center point
        matrix = np.array([
            [sx, 0, cx * (1 - sx)],
            [0, sy, cy * (1 - sy)],
            [0, 0, 1]
        ], dtype=np.float64)
        
    elif transformation_type == "Rotation":
        angle = params.get('angle', 0)
        cx = params.get('center_x', 0)
        cy = params.get('center_y', 0)
        theta = np.radians(angle)
        cos_theta = np.cos(theta)
        sin_theta = np.sin(theta)
        # Rotate around center point
        matrix = np.array([
            [cos_theta, -sin_theta, cx * (1 - cos_theta) + cy * sin_theta],
            [sin_theta, cos_theta, cy * (1 - cos_theta) - cx * sin_theta],
            [0, 0, 1]
        ], dtype=np.float64)
        
    elif transformation_type == "Shearing":
        kx = params.get('kx', 0.0)
        ky = params.get('ky', 0.0)
        matrix = np.array([[1, kx, 0], [ky, 1, 0], [0, 0, 1]], dtype=np.float64)
        
    elif transformation_type == "Reflection":
        axis = params.get('axis', 'X-axis')
        if axis == 'X-axis':
            matrix = np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=np.float64)
        elif axis == 'Y-axis':
            matrix = np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=np.float64)
        elif axis == 'Both':
            matrix = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=np.float64)
        elif axis == 'Origin':
            matrix = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=np.float64)
            
    elif transformation_type == "Composite":
        # Allow multiple transformations
        matrices = params.get('matrices', [])
        matrix = np.eye(3, dtype=np.float64)
        for m in matrices:
            matrix = np.dot(matrix, m)
            
    return matrix

def apply_transformation_opencv(image, matrix):
    """Enhanced transformation using OpenCV with better quality"""
    if not OPENCV_AVAILABLE:
        raise ImportError("OpenCV not available")
        
    # Convert PIL to OpenCV format
    img_array = np.array(image)
    if len(img_array.shape) == 3:
        img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    else:
        img_cv = img_array
    
    height, width = img_cv.shape[:2]
    
    # Use the 2x3 transformation matrix (remove homogeneous coordinate)
    transform_matrix = matrix[:2, :]
    
    # Calculate output size to prevent cropping
    corners = np.array([
        [0, 0, 1],
        [width, 0, 1],
        [width, height, 1],
        [0, height, 1]
    ]).T
    
    transformed_corners = matrix @ corners
    
    min_x = int(np.floor(transformed_corners[0].min()))
    max_x = int(np.ceil(transformed_corners[0].max()))
    min_y = int(np.floor(transformed_corners[1].min()))
    max_y = int(np.ceil(transformed_corners[1].max()))
    
    output_width = max_x - min_x
    output_height = max_y - min_y
    
    # Adjust transformation matrix for translation
    transform_matrix[0, 2] -= min_x
    transform_matrix[1, 2] -= min_y
    
    # Apply transformation
    transformed = cv2.warpAffine(
        img_cv, 
        transform_matrix, 
        (output_width, output_height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(255, 255, 255)
    )
    
    # Convert back to PIL
    if len(transformed.shape) == 3:
        transformed_rgb = cv2.cvtColor(transformed, cv2.COLOR_BGR2RGB)
    else:
        transformed_rgb = transformed
        
    return Image.fromarray(transformed_rgb)

def apply_transformation_pil_enhanced(image, matrix):
    """Enhanced PIL-based transformation with better output sizing"""
    width, height = image.size
    
    # Calculate the bounding box of the transformed image
    corners = np.array([
        [0, 0, 1],
        [width, 0, 1],
        [width, height, 1],
        [0, height, 1]
    ]).T
    
    transformed_corners = matrix @ corners
    
    # Find the bounding box
    min_x = np.floor(transformed_corners[0].min()).astype(int)
    max_x = np.ceil(transformed_corners[0].max()).astype(int)
    min_y = np.floor(transformed_corners[1].min()).astype(int)
    max_y = np.ceil(transformed_corners[1].max()).astype(int)
    
    # Calculate output size
    output_width = max_x - min_x
    output_height = max_y - min_y
    
    # Adjust the transformation matrix to account for the translation
    adjusted_matrix = matrix.copy()
    adjusted_matrix[0, 2] -= min_x
    adjusted_matrix[1, 2] -= min_y
    
    # Extract the 6-parameter affine transformation for PIL
    a, b, c = adjusted_matrix[0]
    d, e, f = adjusted_matrix[1]
    
    # Apply transformation using PIL
    transformed = image.transform(
        (output_width, output_height),
        Image.AFFINE,
        (a, b, c, d, e, f),
        resample=Image.BICUBIC,
        fillcolor=(255, 255, 255)
    )
    
    return transformed

def apply_transformation(image, matrix):
    """Apply transformation with OpenCV if available, otherwise use enhanced PIL"""
    try:
        if OPENCV_AVAILABLE:
            return apply_transformation_opencv(image, matrix)
        else:
            return apply_transformation_pil_enhanced(image, matrix)
    except Exception as e:
        st.warning(f"Primary transformation failed, using basic PIL method: {str(e)}")
        # Basic fallback method
        cols, rows = image.size
        output_size = (cols * 2, rows * 2)
        a, b, c = matrix[0]
        d, e, f = matrix[1]
        transformed = image.transform(
            output_size, 
            Image.AFFINE, 
            (a, b, c, d, e, f), 
            resample=Image.BICUBIC,
            fillcolor=(255, 255, 255)
        )
        return transformed

# Function to format matrix for LaTeX
def matrix_to_latex(matrix):
    return r"\begin{pmatrix}" + r" \\ ".join([" & ".join([f"{val:.2f}" for val in row]) for row in matrix]) + r"\end{pmatrix}"

# New image processing functions
def apply_blur(image, blur_type="gaussian", intensity=1.0):
    """Apply various blur effects to the image"""
    try:
        if blur_type == "gaussian":
            if OPENCV_AVAILABLE:
                # Convert PIL to OpenCV
                img_array = np.array(image)
                if len(img_array.shape) == 3:
                    img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                else:
                    img_cv = img_array
                
                # Apply Gaussian blur
                kernel_size = int(intensity * 10) + 1
                if kernel_size % 2 == 0:
                    kernel_size += 1
                blurred = cv2.GaussianBlur(img_cv, (kernel_size, kernel_size), intensity * 2)
                
                # Convert back to PIL
                if len(blurred.shape) == 3:
                    blurred_rgb = cv2.cvtColor(blurred, cv2.COLOR_BGR2RGB)
                else:
                    blurred_rgb = blurred
                return Image.fromarray(blurred_rgb)
            else:
                # Use PIL ImageFilter
                radius = intensity * 2
                return image.filter(ImageFilter.GaussianBlur(radius=radius))
                
        elif blur_type == "motion":
            if OPENCV_AVAILABLE:
                img_array = np.array(image)
                if len(img_array.shape) == 3:
                    img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                else:
                    img_cv = img_array
                
                # Create motion blur kernel
                size = int(intensity * 15) + 1
                kernel = np.zeros((size, size))
                kernel[int((size-1)/2), :] = np.ones(size)
                kernel = kernel / size
                
                blurred = cv2.filter2D(img_cv, -1, kernel)
                
                if len(blurred.shape) == 3:
                    blurred_rgb = cv2.cvtColor(blurred, cv2.COLOR_BGR2RGB)
                else:
                    blurred_rgb = blurred
                return Image.fromarray(blurred_rgb)
            else:
                # Fallback to box blur
                radius = int(intensity * 3) + 1
                return image.filter(ImageFilter.BoxBlur(radius=radius))
                
        elif blur_type == "radial":
            if SCIPY_AVAILABLE:
                img_array = np.array(image)
                center_x, center_y = img_array.shape[1] // 2, img_array.shape[0] // 2
                
                # Create radial blur effect
                y, x = np.ogrid[:img_array.shape[0], :img_array.shape[1]]
                distance = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                max_distance = np.max(distance)
                
                # Normalize distance and apply blur based on distance from center
                normalized_distance = distance / max_distance
                blur_amount = normalized_distance * intensity * 3
                
                if len(img_array.shape) == 3:
                    blurred = np.zeros_like(img_array)
                    for i in range(img_array.shape[2]):
                        blurred[:,:,i] = ndi.gaussian_filter(img_array[:,:,i], blur_amount)
                else:
                    blurred = ndi.gaussian_filter(img_array, blur_amount)
                
                return Image.fromarray(blurred.astype(np.uint8))
            else:
                # Fallback to gaussian blur
                radius = intensity * 2
                return image.filter(ImageFilter.GaussianBlur(radius=radius))
                
    except Exception as e:
        st.error(f"Blur effect failed: {str(e)}")
        return image

def apply_sharpen(image, sharpen_type="unsharp_mask", intensity=1.0):
    """Apply various sharpening effects to the image"""
    try:
        if sharpen_type == "unsharp_mask":
            if OPENCV_AVAILABLE:
                img_array = np.array(image)
                if len(img_array.shape) == 3:
                    img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                else:
                    img_cv = img_array
                
                # Create Gaussian blur
                gaussian = cv2.GaussianBlur(img_cv, (0, 0), 2.0)
                
                # Unsharp mask
                sharpened = cv2.addWeighted(img_cv, 1.0 + intensity, gaussian, -intensity, 0)
                
                if len(sharpened.shape) == 3:
                    sharpened_rgb = cv2.cvtColor(sharpened, cv2.COLOR_BGR2RGB)
                else:
                    sharpened_rgb = sharpened
                return Image.fromarray(np.clip(sharpened_rgb, 0, 255).astype(np.uint8))
            else:
                # Use PIL enhancement
                enhancer = ImageEnhance.Sharpness(image)
                return enhancer.enhance(1.0 + intensity)
                
        elif sharpen_type == "laplacian":
            if OPENCV_AVAILABLE:
                img_array = np.array(image)
                if len(img_array.shape) == 3:
                    img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                else:
                    img_cv = img_array
                
                # Apply Laplacian sharpening
                laplacian = cv2.Laplacian(img_cv, cv2.CV_64F)
                sharpened = img_cv - intensity * laplacian
                
                if len(sharpened.shape) == 3:
                    sharpened_rgb = cv2.cvtColor(sharpened, cv2.COLOR_BGR2RGB)
                else:
                    sharpened_rgb = sharpened
                return Image.fromarray(np.clip(sharpened_rgb, 0, 255).astype(np.uint8))
            else:
                # Use PIL filter
                kernel = ImageFilter.Kernel((3, 3), [-1, -1, -1, -1, 8 + intensity, -1, -1, -1, -1])
                return image.filter(kernel)
                
        elif sharpen_type == "high_pass":
            if SCIPY_AVAILABLE:
                img_array = np.array(image).astype(np.float64)
                
                # Create high-pass filter
                if len(img_array.shape) == 3:
                    sharpened = np.zeros_like(img_array)
                    for i in range(img_array.shape[2]):
                        # Apply high-pass filter
                        low_pass = ndi.gaussian_filter(img_array[:,:,i], sigma=1.0)
                        high_pass = img_array[:,:,i] - low_pass
                        sharpened[:,:,i] = img_array[:,:,i] + intensity * high_pass
                else:
                    low_pass = ndi.gaussian_filter(img_array, sigma=1.0)
                    high_pass = img_array - low_pass
                    sharpened = img_array + intensity * high_pass
                
                return Image.fromarray(np.clip(sharpened, 0, 255).astype(np.uint8))
            else:
                # Fallback to PIL sharpness enhancement
                enhancer = ImageEnhance.Sharpness(image)
                return enhancer.enhance(1.0 + intensity)
                
    except Exception as e:
        st.error(f"Sharpen effect failed: {str(e)}")
        return image



# Team data
TEAM_MEMBERS = [
    {
        "name": "Brilliant Trystan Frex Sumampouw",
        "avatar": "BS",
    },
    {
        "name": "Mishka Pramudya Ethen Barnes",
        "avatar": "MB", 
    },
    {
        "name": "Immanuel Edgar Aritonang",
        "avatar": "IA",
    }
]

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = 'welcome'
if 'sidebar_visible' not in st.session_state:
    st.session_state.sidebar_visible = True

# Show library status
status_messages = []
if not OPENCV_AVAILABLE:
    status_messages.append("OpenCV not available - install with: `pip install opencv-python`")
if not SCIPY_AVAILABLE:
    status_messages.append("SciPy not available - install with: `pip install scipy`")

if status_messages:
    st.info("Optional libraries: " + " | ".join(status_messages))

# Navigation
nav_col1, nav_col2, nav_col3, nav_col4 = st.columns(4)
with nav_col1:
    if st.button("Home"):
        st.session_state.page = 'welcome'
        st.rerun()
with nav_col2:
    if st.button("Transformations"):
        st.session_state.page = 'app'
        st.rerun()
with nav_col3:
    if st.button("Image Effects"):
        st.session_state.page = 'effects'
        st.rerun()
with nav_col4:
    if st.button("Team"):
        st.session_state.page = 'team'
        st.rerun()

st.markdown("---")

# Welcome Page
if st.session_state.page == 'welcome':
    st.title("Matrix Transformations Studio")
    st.markdown("### Advanced Image Processing with Mathematical Precision")
    
    st.markdown("""
    <div class="card">
    <h3>About This Application</h3>
    <p>Our Matrix Transformations Studio provides a powerful, intuitive interface for applying 
    mathematical transformations to images. Built with advanced algorithms and optimized for 
    both educational and professional use.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature highlights
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="card">
            <h4>Key Features</h4>
            <ul>
                <li>Real-time transformation preview</li>
                <li>Advanced image effects (blur, sharpen)</li>
                <li>High-quality OpenCV processing</li>
                <li>Interactive parameter controls</li>
                <li>Mathematical matrix visualization</li>
                <li>Multiple transformation types</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="card">
            <h4>Available Tools</h4>
            <ul>
                <li><strong>Transformations:</strong> Translation, Scaling, Rotation, Shearing, Reflection</li>
                <li><strong>Blur Effects:</strong> Gaussian, Motion, Radial</li>
                <li><strong>Sharpening:</strong> Unsharp Mask, Laplacian, High-pass</li>
                <li><strong>Quality:</strong> High-resolution processing with OpenCV support</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# Team Page
elif st.session_state.page == 'team':
    st.title("Meet Our Team")
    st.markdown("### Matrix Transformations Studio")
    
    # Display team members in a grid
    cols = st.columns(3)
    
    for idx, member in enumerate(TEAM_MEMBERS):
        with cols[idx]:
            st.markdown(f"""
            <div class="team-card">
                <div class="team-avatar">{member['avatar']}</div>
                <h3>{member['name']}</h3>
            </div>
            """, unsafe_allow_html=True)

# App Page
elif st.session_state.page == 'app':
    # Sidebar toggle button
    col_toggle, col_title = st.columns([1, 6])
    
    with col_toggle:
        if st.button("☰" if st.session_state.sidebar_visible else "→", 
                    help="Toggle sidebar visibility",
                    key="sidebar_toggle"):
            st.session_state.sidebar_visible = not st.session_state.sidebar_visible
            st.rerun()
    
    with col_title:
        st.title("Matrix Transformations Application")
    
    # Apply CSS class based on sidebar visibility
    if not st.session_state.sidebar_visible:
        st.markdown("""
        <style>
        .stApp {
            --sidebar-width: 0px;
        }
        .css-1d391kg, .css-1lcbmhc {
            display: none !important;
        }
        .main .block-container {
            margin-left: 0 !important;
            max-width: 100% !important;
        }
        </style>
        """, unsafe_allow_html=True)
    
    # Image Upload Section
    st.markdown("### Image Upload")
    uploaded_file = st.file_uploader(
        "Choose an image file", 
        type=["png", "jpg", "jpeg", "bmp", "tiff"],
        help="Upload image files (PNG, JPG, JPEG, BMP, TIFF)"
    )
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.success(f"Image loaded: {image.size[0]} × {image.size[1]} pixels")
        
        # Sidebar Controls (only show if sidebar is visible)
        if st.session_state.sidebar_visible:
            st.sidebar.markdown("## Transformation Controls")
            
            transformation_type = st.sidebar.selectbox(
                "Transformation Type", 
                ["Translation", "Scaling", "Rotation", "Shearing", "Reflection"]
            )
            
            # Enhanced parameter controls
            params = {}
            if transformation_type == "Translation":
                st.sidebar.markdown("**Translation Parameters**")
                params['tx'] = st.sidebar.slider("X Translation", -300, 300, 0)
                params['ty'] = st.sidebar.slider("Y Translation", -300, 300, 0)
                
            elif transformation_type == "Scaling":
                st.sidebar.markdown("**Scaling Parameters**")
                params['sx'] = st.sidebar.slider("X Scale", 0.1, 5.0, 1.0, 0.1)
                params['sy'] = st.sidebar.slider("Y Scale", 0.1, 5.0, 1.0, 0.1)
                params['center_x'] = image.size[0] // 2
                params['center_y'] = image.size[1] // 2
                
            elif transformation_type == "Rotation":
                st.sidebar.markdown("**Rotation Parameters**")
                params['angle'] = st.sidebar.slider("Angle (degrees)", -180, 180, 0)
                params['center_x'] = image.size[0] // 2
                params['center_y'] = image.size[1] // 2
                
            elif transformation_type == "Shearing":
                st.sidebar.markdown("**Shearing Parameters**")
                params['kx'] = st.sidebar.slider("X Shear", -2.0, 2.0, 0.0, 0.1)
                params['ky'] = st.sidebar.slider("Y Shear", -2.0, 2.0, 0.0, 0.1)
                
            elif transformation_type == "Reflection":
                st.sidebar.markdown("**Reflection Parameters**")
                params['axis'] = st.sidebar.selectbox("Reflection Axis", 
                                                    ["X-axis", "Y-axis", "Both", "Origin"])
            
            # Generate and display matrix
            matrix = get_transformation_matrix(transformation_type, **params)
            
            st.sidebar.markdown("---")
            st.sidebar.markdown("### Transformation Matrix")
            st.sidebar.markdown('<div class="matrix-container">', unsafe_allow_html=True)
            st.sidebar.latex(matrix_to_latex(matrix))
            st.sidebar.markdown('</div>', unsafe_allow_html=True)
            
            # Matrix determinant and properties
            det = np.linalg.det(matrix[:2, :2])
            st.sidebar.markdown(f"**Determinant:** {det:.3f}")
            if abs(det) < 1e-6:
                st.sidebar.warning("Singular matrix - transformation may cause distortion")
            elif det < 0:
                st.sidebar.info("Orientation-reversing transformation")
            
            # Reset button
            if st.sidebar.button("Reset All Parameters"):
                st.rerun()
        else:
            # Default parameters when sidebar is hidden
            transformation_type = "Translation"
            params = {'tx': 0, 'ty': 0}
            matrix = get_transformation_matrix(transformation_type, **params)
            
            # Show controls in main area when sidebar is hidden
            st.markdown("### Transformation Controls")
            col1, col2 = st.columns(2)
            
            with col1:
                transformation_type = st.selectbox(
                    "Transformation Type", 
                    ["Translation", "Scaling", "Rotation", "Shearing", "Reflection"]
                )
            
            with col2:
                if st.button("Reset Parameters"):
                    st.rerun()
            
            # Parameter controls in main area
            if transformation_type == "Translation":
                col1, col2 = st.columns(2)
                with col1:
                    params['tx'] = st.slider("X Translation", -300, 300, 0)
                with col2:
                    params['ty'] = st.slider("Y Translation", -300, 300, 0)
                    
            elif transformation_type == "Scaling":
                col1, col2 = st.columns(2)
                with col1:
                    params['sx'] = st.slider("X Scale", 0.1, 5.0, 1.0, 0.1)
                with col2:
                    params['sy'] = st.slider("Y Scale", 0.1, 5.0, 1.0, 0.1)
                params['center_x'] = image.size[0] // 2
                params['center_y'] = image.size[1] // 2
                
            elif transformation_type == "Rotation":
                params['angle'] = st.slider("Angle (degrees)", -180, 180, 0)
                params['center_x'] = image.size[0] // 2
                params['center_y'] = image.size[1] // 2
                
            elif transformation_type == "Shearing":
                col1, col2 = st.columns(2)
                with col1:
                    params['kx'] = st.slider("X Shear", -2.0, 2.0, 0.0, 0.1)
                with col2:
                    params['ky'] = st.slider("Y Shear", -2.0, 2.0, 0.0, 0.1)
                    
            elif transformation_type == "Reflection":
                params['axis'] = st.selectbox("Reflection Axis", 
                                            ["X-axis", "Y-axis", "Both", "Origin"])
            
            # Generate matrix
            matrix = get_transformation_matrix(transformation_type, **params)
            
            # Show matrix in main area
            st.markdown("### Transformation Matrix")
            st.latex(matrix_to_latex(matrix))
            
            # Matrix properties
            det = np.linalg.det(matrix[:2, :2])
            st.markdown(f"**Determinant:** {det:.3f}")
            if abs(det) < 1e-6:
                st.warning("Singular matrix - transformation may cause distortion")
            elif det < 0:
                st.info("Orientation-reversing transformation")
        
        # Apply transformation
        with st.spinner("Applying transformation..."):
            transformed_image = apply_transformation(image, matrix)
        
        # Display results
        st.markdown("### Results")
        
        tab1, tab2, tab3, tab4 = st.tabs(["Comparison", "Original", "Transformed", "Analysis"])
        
        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown('<div class="image-box">', unsafe_allow_html=True)
                st.markdown("**Original Image**")
                st.image(image, use_column_width=True)
                st.markdown(f"Size: {image.size[0]} × {image.size[1]} px")
                st.markdown('</div>', unsafe_allow_html=True)
                
            with col2:
                st.markdown('<div class="image-box">', unsafe_allow_html=True)
                st.markdown("**Transformed Image**")
                st.image(transformed_image, use_column_width=True)
                st.markdown(f"Size: {transformed_image.size[0]} × {transformed_image.size[1]} px")
                st.markdown('</div>', unsafe_allow_html=True)
        
        with tab2:
            st.image(image, caption="Original Image", use_column_width=True)
            
        with tab3:
            st.image(transformed_image, caption=f"Transformed: {transformation_type}", use_column_width=True)
            
        with tab4:
            # Analysis section
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                <div class="card">
                    <h4>Transformation</h4>
                    <p><strong>Type:</strong> {}</p>
                    <p><strong>Matrix:</strong> 3×3 Affine</p>
                    <p><strong>Determinant:</strong> {:.3f}</p>
                </div>
                """.format(transformation_type, det), unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div class="card">
                    <h4>Dimensions</h4>
                    <p><strong>Original:</strong> {} × {}</p>
                    <p><strong>Transformed:</strong> {} × {}</p>
                    <p><strong>Ratio:</strong> {:.2f}×</p>
                </div>
                """.format(
                    image.size[0], image.size[1],
                    transformed_image.size[0], transformed_image.size[1],
                    (transformed_image.size[0] * transformed_image.size[1]) / (image.size[0] * image.size[1])
                ), unsafe_allow_html=True)
            
            with col3:
                st.markdown("""
                <div class="card">
                    <h4>Status</h4>
                    <p><strong>Processing:</strong> Complete</p>
                    <p><strong>Quality:</strong> High</p>
                    <p><strong>Method:</strong> {}</p>
                </div>
                """.format("OpenCV" if OPENCV_AVAILABLE else "PIL Enhanced"), unsafe_allow_html=True)
            
            # Download button
            st.markdown("### Export")
            if st.button("Download Transformed Image"):
                # Convert to bytes for download
                import io
                img_buffer = io.BytesIO()
                transformed_image.save(img_buffer, format='PNG')
                img_buffer.seek(0)
                
                st.download_button(
                    label="Download PNG",
                    data=img_buffer.getvalue(),
                    file_name=f"transformed_{transformation_type.lower()}_{int(time.time())}.png",
                    mime="image/png"
                )
            
    else:
        st.markdown("""
        <div class="card" style="text-align: center; padding: 3rem;">
            <h2>Ready for Processing</h2>
            <p>Upload an image above to start applying matrix transformations</p>
            <p><em>Supported formats: PNG, JPG, JPEG, BMP, TIFF</em></p>
        </div>
        """, unsafe_allow_html=True)

# Image Effects Page
elif st.session_state.page == 'effects':
    st.title("Advanced Image Effects")
    st.markdown("### Apply blur and sharpen effects")
    
    # Image Upload Section
    st.markdown("### Image Upload")
    uploaded_file = st.file_uploader(
        "Choose an image file for effects", 
        type=["png", "jpg", "jpeg", "bmp", "tiff"],
        help="Upload image files (PNG, JPG, JPEG, BMP, TIFF)",
        key="effects_uploader"
    )
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.success(f"Image loaded: {image.size[0]} × {image.size[1]} pixels")
        
        # Effect selection tabs
        effect_tab1, effect_tab2 = st.tabs(["🌫️ Blur Effects", "✨ Sharpen Effects"])
        
        with effect_tab1:
            st.markdown("### Blur Effects")
            
            col1, col2 = st.columns([1, 2])
            
            with col1:
                blur_type = st.selectbox(
                    "Blur Type",
                    ["gaussian", "motion", "radial"],
                    format_func=lambda x: {
                        "gaussian": "Gaussian Blur",
                        "motion": "Motion Blur", 
                        "radial": "Radial Blur"
                    }[x]
                )
                
                blur_intensity = st.slider("Blur Intensity", 0.1, 5.0, 1.0, 0.1)
                
                if st.button("Apply Blur", key="apply_blur"):
                    with st.spinner("Applying blur effect..."):
                        blurred_image = apply_blur(image, blur_type, blur_intensity)
                    
                    st.session_state.processed_image = blurred_image
                    st.success("Blur effect applied!")
            
            with col2:
                if 'processed_image' in st.session_state:
                    st.image(st.session_state.processed_image, caption=f"{blur_type.title()} Blur Applied", use_column_width=True)
                else:
                    st.image(image, caption="Original Image", use_column_width=True)
        
        with effect_tab2:
            st.markdown("### Sharpen Effects")
            
            col1, col2 = st.columns([1, 2])
            
            with col1:
                sharpen_type = st.selectbox(
                    "Sharpen Type",
                    ["unsharp_mask", "laplacian", "high_pass"],
                    format_func=lambda x: {
                        "unsharp_mask": "Unsharp Mask",
                        "laplacian": "Laplacian",
                        "high_pass": "High-pass Filter"
                    }[x]
                )
                
                sharpen_intensity = st.slider("Sharpen Intensity", 0.1, 3.0, 1.0, 0.1)
                
                if st.button("Apply Sharpen", key="apply_sharpen"):
                    with st.spinner("Applying sharpen effect..."):
                        sharpened_image = apply_sharpen(image, sharpen_type, sharpen_intensity)
                    
                    st.session_state.processed_image = sharpened_image
                    st.success("Sharpen effect applied!")
            
            with col2:
                if 'processed_image' in st.session_state:
                    st.image(st.session_state.processed_image, caption=f"{sharpen_type.replace('_', ' ').title()} Applied", use_column_width=True)
                else:
                    st.image(image, caption="Original Image", use_column_width=True)
        

        
        # Comparison and download section
        if 'processed_image' in st.session_state:
            st.markdown("---")
            st.markdown("### Comparison & Export")
            
            comparison_col1, comparison_col2 = st.columns(2)
            
            with comparison_col1:
                st.markdown("**Original**")
                st.image(image, use_column_width=True)
                
            with comparison_col2:
                st.markdown("**Processed**")
                st.image(st.session_state.processed_image, use_column_width=True)
            
            # Download processed image
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col2:
                if st.button("Download Processed Image", key="download_effects"):
                    img_buffer = io.BytesIO()
                    
                    # Handle RGBA images
                    if st.session_state.processed_image.mode == 'RGBA':
                        st.session_state.processed_image.save(img_buffer, format='PNG')
                        file_ext = "png"
                        mime_type = "image/png"
                    else:
                        st.session_state.processed_image.save(img_buffer, format='JPEG', quality=95)
                        file_ext = "jpg"
                        mime_type = "image/jpeg"
                    
                    img_buffer.seek(0)
                    
                    st.download_button(
                        label=f"Download {file_ext.upper()}",
                        data=img_buffer.getvalue(),
                        file_name=f"processed_image_{int(time.time())}.{file_ext}",
                        mime=mime_type
                    )
            
            # Reset button
            with col3:
                if st.button("Reset", key="reset_effects"):
                    if 'processed_image' in st.session_state:
                        del st.session_state.processed_image
                    st.rerun()
    
    else:
        st.markdown("""
        <div class="card" style="text-align: center; padding: 3rem;">
            <h2>Ready for Image Effects</h2>
            <p>Upload an image above to start applying advanced effects</p>
            <p><em>Available: Blur and Sharpen Effects</em></p>
        </div>
        """, unsafe_allow_html=True)
