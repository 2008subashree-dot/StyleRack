document.addEventListener("DOMContentLoaded", () => {

    // Fade flash messages
    document.querySelectorAll(".flash").forEach((item) => {
        window.setTimeout(() => item.classList.add("fade"), 4200);
    });

    // Validate quantity inputs
    document.querySelectorAll('input[type="number"]').forEach((input) => {
        input.addEventListener("change", () => {
            const min = Number(input.min || 0);
            const max = Number(input.max || 999);
            let value = Number(input.value || min);
            input.value = Math.max(min, Math.min(max, value));
        });
    });

    // JavaScript cart array
    let cartItems = [];

    // Read products from the shopping bag
    document.querySelectorAll(".cart-row").forEach((row) => {
        const product = {
            id: row.dataset.productId,
            price: Number(row.dataset.price),
            quantity: Number(row.querySelector(".cart-quantity").value),
            row: row
        };

        cartItems.push(product);
    });

    // Calculate and display cart total
    function updateCartTotal() {
        let total = 0;

        cartItems.forEach((item) => {
            const subtotal = item.price * item.quantity;
            total += subtotal;

            item.row.querySelector(".cart-subtotal").textContent =
                "₹" + subtotal.toFixed(0);
        });

        const subtotalElement = document.getElementById("cart-subtotal");
        const totalElement = document.getElementById("cart-total");

        if (subtotalElement) {
            subtotalElement.textContent = "₹" + total.toFixed(0);
        }

        if (totalElement) {
            totalElement.textContent = "₹" + total.toFixed(0);
        }
    }

    // Update total instantly when quantity changes
    document.querySelectorAll(".cart-quantity").forEach((input) => {
        input.addEventListener("input", () => {
            const row = input.closest(".cart-row");

            const item = cartItems.find(
                (product) => product.id === row.dataset.productId
            );

            if (item) {
                item.quantity = Math.max(
                    0,
                    Math.min(Number(input.max), Number(input.value || 0))
                );

                input.value = item.quantity;
                updateCartTotal();
            }
        });
    });

    updateCartTotal();

});