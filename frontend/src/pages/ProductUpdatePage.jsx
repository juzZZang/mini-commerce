import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";

function ProductUpdatePage() {
    const { productId } = useParams();
    const navigate = useNavigate();

    const [name, setName] = useState("");
    const [price, setPrice] = useState("");
    const [category, setCategory] = useState("Fashion");

    useEffect(() => {
        fetch(`http://localhost:8000/products/${productId}`)
            .then((response) => response.json())
            .then((data) => {
                setName(data.name);
                setPrice(data.price);
                setCategory(data.category);
            });
    }, [productId]);

    const handleSubmit = async (e) => {
        e.preventDefault();

        const response = await fetch(
            `http://localhost:8000/products/${productId}`, 
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ 
                    name: name,
                    price: Number(price),
                    category: category
                })
            }
        );

        if (response.ok) {
            alert("상품이 수정되었습니다.");
            navigate(`/products/${productId}`);
        } else {
            alert("상품 수정에 실패했습니다.");
        }
    };

    return (
        <section className="rounded-3xl bg-white p-8 shadow-sm">
            <h1 className="text-3xl font-bold">상품 수정</h1>

            <form onSubmit={handleSubmit} className="mt-6 space-y-4">
                <input
                    type="text"
                    placeholder="상품명"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full rounded-xl border px-4 py-3"
                    required
                />

                <input
                    type="number"
                    placeholder="가격"
                    value={price}
                    onChange={(e) => setPrice(e.target.value)}
                    className="w-full rounded-xl border px-4 py-3"
                    min="0"
                    required
                />
                <select
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                    className="w-full rounded-xl border px-4 py-3"
                >
                    <option value="Fashion">Fashion</option>
                    <option value="Shoes">Shoes</option>
                    <option value="Accessories">Accessories</option>
                    <option value="Electronics">Electronics</option>
                </select>

                <button
                    type="submit"
                    className="w-full rounded-xl bg-black px-6 py-3 text-white"
                    >
                    상품 수정
                </button>
            </form>
        </section>
    );
}

export default ProductUpdatePage;