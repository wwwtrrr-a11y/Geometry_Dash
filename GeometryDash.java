import javax.swing.*;
import java.awt.*;
import java.awt.event.*;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.Random;

public class GeometryDash extends JPanel implements ActionListener, KeyListener {

    // Настройки окна и физики
    private static final int WIDTH = 800;
    private static final int HEIGHT = 400;
    private static final int GROUND_Y = 320;
    private static final int PLAYER_SIZE = 30;
    private static final double GRAVITY = 0.8;
    private static final double JUMP_FORCE = -13.0;
    private static final int GAME_SPEED = 7;

    // Параметры игрока
    private double playerY = GROUND_Y - PLAYER_SIZE;
    private double velocityY = 0;
    private boolean isJumping = false;
    private double rotationAngle = 0;

    // Препятствия и состояние игры
    private ArrayList<Rectangle> spikes = new ArrayList<>();
    private Timer timer;
    private Random random = new Random();
    private int score = 0;
    private int spawnCooldown = 0;
    private boolean gameOver = false;

    public GeometryDash() {
        setPreferredSize(new Dimension(WIDTH, HEIGHT));
        setBackground(new Color(25, 25, 45));
        setFocusable(true);
        addKeyListener(this);

        // Игровой цикл (~60 FPS)
        timer = new Timer(16, this);
        timer.start();
    }

    @Override
    protected void paintComponent(Graphics g) {
        super.paintComponent(g);
        Graphics2D g2d = (Graphics2D) g;
        g2d.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);

        // Пол
        g2d.setColor(new Color(45, 45, 80));
        g2d.fillRect(0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y);
        g2d.setColor(Color.CYAN);
        g2d.drawLine(0, GROUND_Y, WIDTH, GROUND_Y);

        // Игрок (с вращением в прыжке)
        g2d.setColor(Color.YELLOW);
        int playerX = 100;
        g2d.rotate(Math.toRadians(rotationAngle), playerX + PLAYER_SIZE / 2.0, playerY + PLAYER_SIZE / 2.0);
        g2d.fillRect(playerX, (int) playerY, PLAYER_SIZE, PLAYER_SIZE);
        g2d.setColor(Color.BLACK);
        g2d.drawRect(playerX, (int) playerY, PLAYER_SIZE, PLAYER_SIZE);
        // Сброс вращения для остальных объектов
        g2d.rotate(-Math.toRadians(rotationAngle), playerX + PLAYER_SIZE / 2.0, playerY + PLAYER_SIZE / 2.0);

        // Шипы (треугольники)
        g2d.setColor(new Color(255, 60, 80));
        for (Rectangle spike : spikes) {
            int[] xPoints = {spike.x, spike.x + spike.width / 2, spike.x + spike.width};
            int[] yPoints = {spike.y + spike.height, spike.y, spike.y + spike.height};
            g2d.fillPolygon(xPoints, yPoints, 3);
        }

        // Интерфейс (счёт и экран проигрыша)
        g2d.setColor(Color.WHITE);
        g2d.setFont(new Font("Arial", Font.BOLD, 20));
        g2d.drawString("Счёт: " + score, 20, 35);

        if (gameOver) {
            g2d.setColor(new Color(0, 0, 0, 150));
            g2d.fillRect(0, 0, WIDTH, HEIGHT);
            g2d.setColor(Color.WHITE);
            g2d.setFont(new Font("Arial", Font.BOLD, 36));
            g2d.drawString("ИГРА ОКОНЧЕНА", WIDTH / 2 - 150, HEIGHT / 2 - 10);
            g2d.setFont(new Font("Arial", Font.PLAIN, 18));
            g2d.drawString("Нажмите R или ПРОБЕЛ для рестарта", WIDTH / 2 - 155, HEIGHT / 2 + 30);
        }
    }

    @Override
    public void actionPerformed(ActionEvent e) {
        if (gameOver) return;

        // Физика прыжка и гравитация
        velocityY += GRAVITY;
        playerY += velocityY;

        if (playerY >= GROUND_Y - PLAYER_SIZE) {
            playerY = GROUND_Y - PLAYER_SIZE;
            velocityY = 0;
            isJumping = false;
            // Выравнивание угла при приземлении
            rotationAngle = Math.round(rotationAngle / 90.0) * 90;
        } else {
            // Вращение куба в воздухе
            rotationAngle += 5.5;
        }

        // Генерация шипов
        if (spawnCooldown <= 0) {
            spikes.add(new Rectangle(WIDTH, GROUND_Y - 30, 30, 30));
            spawnCooldown = 45 + random.nextInt(45); // Случайный интервал
        } else {
            spawnCooldown--;
        }

        // Движение препятствий и проверка столкновений
        // Уменьшенный хитбокс игрока для честной игры
        Rectangle playerHitbox = new Rectangle(100 + 4, (int) playerY + 4, PLAYER_SIZE - 8, PLAYER_SIZE - 8);
        Iterator<Rectangle> it = spikes.iterator();
        while (it.hasNext()) {
            Rectangle spike = it.next();
            spike.x -= GAME_SPEED;

            // Уменьшенный хитбокс шипа
            Rectangle spikeHitbox = new Rectangle(spike.x + 8, spike.y + 8, spike.width - 16, spike.height - 8);
            if (playerHitbox.intersects(spikeHitbox)) {
                gameOver = true;
            }

            if (spike.x + spike.width < 0) {
                it.remove();
                score++;
            }
        }

        repaint();
    }

    private void jump() {
        if (!isJumping) {
            velocityY = JUMP_FORCE;
            isJumping = true;
        }
    }

    private void restart() {
        playerY = GROUND_Y - PLAYER_SIZE;
        velocityY = 0;
        isJumping = false;
        rotationAngle = 0;
        spikes.clear();
        score = 0;
        gameOver = false;
    }

    @Override
    public void keyPressed(KeyEvent e) {
        int key = e.getKeyCode();
        if (key == KeyEvent.VK_SPACE || key == KeyEvent.VK_UP || key == KeyEvent.VK_W) {
            if (gameOver) {
                restart();
            } else {
                jump();
            }
        } else if (key == KeyEvent.VK_R && gameOver) {
            restart();
        }
    }

    @Override
    public void keyReleased(KeyEvent e) {}

    @Override
    public void keyTyped(KeyEvent e) {}

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            JFrame frame = new JFrame("Geometry Dash Java");
            frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            frame.setResizable(false);
            frame.add(new GeometryDash());
            frame.pack();
            frame.setLocationRelativeTo(null);
            frame.setVisible(true);
        });
    }
}