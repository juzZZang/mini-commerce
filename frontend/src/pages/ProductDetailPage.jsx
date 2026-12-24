import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";

function ProductDetailPage() {
    const { productId } = useParams();
    const [product, setProduct] = useState(null);
    const navigate = useNavigate();

    useEffect(() => {
        fetch(`http://127.0.0.1:8000/products/${productId}`)
            .then((response) => response.json())
            .then((data) => setProduct(data));
    }, [productId]);

    if (!product) {
        return <div>상품을 불러오는 중...</div>;
    }

    const handleDelete = async () => {
        if (!window.confirm("정말 삭제하시겠습니까?")) {
            return;
        }

        const response = await fetch(`http://127.0.0.1:8000/products/${productId}`, 
            {
                method: "DELETE"
            }
        );

        if (response.ok) {
            alert("상품이 삭제되었습니다.");
            navigate("/");
        } else {
            alert("상품 삭제에 실패했습니다.");
        }
    };

    return (
        <div>
            <h1>{product.name}</h1>
            <p>가격: {product.price}원</p>
            <p>카테고리: {product.category}</p>
            <button
                onClick={() => navigate(`/products/${productId}/edit`)}
                className="mt-4 rounded-xl bg-black px-5 py-3 text-white"
            >
                상품 수정
            </button>
            <button
                onClick={handleDelete}
                className="mt-3 ml-4 rounded-xl bg-red-600 px-5 py-3 text-white"
            >
                상품 삭제
            </button>
        </div>
    );
}

export default ProductDetailPage;