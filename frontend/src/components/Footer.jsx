

function Footer() {

    return (
        <footer>
            <p>&copy;
                {
                    new Date().toLocaleDateString('ru-RU', {
                        day: 'numeric',
                        month: 'numeric',
                        year: 'numeric'
                    })
                } Example shopapp</p>
        </footer>
    );
}

export default Footer
