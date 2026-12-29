/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.gltextures.SmartTexture;
import com.watabou.gltextures.TextureCache;
import com.watabou.glwrap.Matrix;
import com.watabou.glwrap.Vertexbuffer;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.MovieClip;
import com.watabou.noosa.NoosaScript;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.nio.Buffer;

public class ItemSprite extends MovieClip {

	public static final int SIZE	= 16;
	
	private static final float DROP_INTERVAL = 0.4f;
	
	public Heap heap;
	
	private Glowing glowing;
	//FIXME: a lot of this emitter functionality isn't very well implemented.
	//right now I want to ship 0.3.0, but should refactor in the future.
	protected Emitter emitter;
	private float phase;
	private boolean glowUp;
	private boolean glowAlt;
	
	private float dropInterval;

	//the amount the sprite is raised from flat when viewed in a raised perspective
	protected float perspectiveRaise    = 5 / 16f; //5 pixels

	//the width and height of the shadow are a percentage of sprite size
	//offset is the number of pixels the shadow is moved down or up (handy for some animations)
	protected boolean renderShadow  = false;
	protected float shadowWidth     = 1f;
	protected float shadowHeight    = 0.25f;
	protected float shadowOffset    = 0.5f;
	
	public ItemSprite() {
		this( ItemSpriteSheet.SOMETHING, null );
	}
	
	public ItemSprite( Heap heap ){
		super(Assets.Sprites.ITEMS);
		view( heap );
	}
	
	public ItemSprite( Item item ) {
		super(Assets.Sprites.ITEMS);
		view( item );
	}
	
	public ItemSprite( int image ){
		this( image, null );
	}
	
	public ItemSprite( int image, Glowing glowing ) {
		super( Assets.Sprites.ITEMS );
		
		view(image, glowing);
	}
	
	public void link() {
		link(heap);
	}
	
	public void link( Heap heap ) {
		this.heap = heap;
		view(heap);
		renderShadow = true;
		visible = heap.seen;
		place(heap.pos);
	}
	
	@Override
	public void revive() {
		super.revive();
		
		speed.set( 0 );
		acc.set( 0 );
		dropInterval = 0;
		
		heap = null;
		if (emitter != null) {
			emitter.killAndErase();
			emitter = null;
		}
	}

	@Override
	public void copy(Image other) {
		super.copy(other);

		if (other instanceof ItemSprite && ((ItemSprite) other).glowing != null){
			glow(((ItemSprite) other).glowing);
		}

	}

	public void visible(boolean value){
		this.visible = value;
		if (emitter != null && !visible){
			emitter.killAndErase();
			emitter = null;
		}
	}
	
	public PointF worldToCamera( int cell ) {
		final int csize = DungeonTilemap.SIZE;
		
		return new PointF(
				PixelScene.align(Camera.main, ((cell % Dungeon.level.width()) + 0.5f) * csize - width() * 0.5f),
				PixelScene.align(Camera.main, ((cell / Dungeon.level.width()) + 1.0f) * csize - height() - csize * perspectiveRaise)
		);
	}
	
	public void place( int p ) {
		if (Dungeon.level != null) {
			point(worldToCamera(p));
			shadowOffset = 0.5f;
		}
	}
	
	public void drop() {

		if (heap.isEmpty()) {
			return;
		} else if (heap.size() == 1){
			// normally this would happen for any heap, however this is not applied to heaps greater than 1 in size
			// in order to preserve an amusing visual bug/feature that used to trigger for heaps with size > 1
			// where as long as the player continually taps, the heap sails up into the air.
			place(heap.pos);
		}
			
		dropInterval = DROP_INTERVAL;
		
		speed.set( 0, -100 );
		acc.set(0, -speed.y / DROP_INTERVAL * 2);
		
		if (heap != null && heap.seen && heap.peek() instanceof Gold) {
			CellEmitter.center( heap.pos ).burst( Speck.factory( Speck.COIN ), 5 );
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 1, 1, Random.Float( 0.9f, 1.1f ) );
		}
	}
	
	public void drop( int from ) {

		if (heap.pos == from) {
			drop();
		} else {
			
			float px = x;
			float py = y;
			drop();
			
			place(from);
	
			speed.offset((px - x) / DROP_INTERVAL, (py - y) / DROP_INTERVAL);
		}
	}

	public ItemSprite view( Item item ){
		//모드: 어나더 마스터의 장비는 반투명한 자수정빛(적뢰의 성은 붉은빛)이 덧씌워짐 — 마법부여처럼 색만
		Glowing g = item.glowing();
		if (g == null && item.masterForged) g = com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.masterGlow( item );
		view(item.image(), g);
		Emitter emitter = item.emitter();
		if (emitter != null && parent != null) {
			emitter.pos( this );
			parent.add( emitter );
			this.emitter = emitter;
		}
		return this;
	}
	
	public ItemSprite view( Heap heap ){
		if (heap.size() <= 0 || heap.items == null){
			return view( 0, null );
		}

		switch (heap.type) {
			case HEAP: case FOR_SALE:
				view( heap.peek() ); break;
			case CHEST:
				view( ItemSpriteSheet.CHEST, null ); break;
			case LOCKED_CHEST:
				view( ItemSpriteSheet.LOCKED_CHEST, null ); break;
			case CRYSTAL_CHEST:
				view( ItemSpriteSheet.CRYSTAL_CHEST, null ); break;
			case TOMB:
				view( ItemSpriteSheet.TOMB, null ); break;
			case SKELETON:
				view( ItemSpriteSheet.BONES, null ); break;
			case REMAINS:
				view( ItemSpriteSheet.REMAINS, null ); break;
			default:
				view( 0, null );
		}

		alpha( heap.hidden ? 0.1f : 1f);

		return this;
	}
	
	public ItemSprite view( int image, Glowing glowing ) {
		//no need to call the texture method, we set the frame right after
		texture = TextureCache.get( ItemSpriteSheet.getTex(image) );
		frame( image );
		glow( glowing );
		if (this.emitter != null) this.emitter.killAndErase();
		emitter = null;
		return this;
	}

	//모드: 움직이는 큰 그림 (대 정령사의 완드 등)
	private int hdAnim = -1;
	private int hdFrame = 0;

	private void hdFrame( int image, int f ){
		frame( ItemSpriteSheet.HD.rect( image, f ) );
		float k = ItemSpriteSheet.HD.shown( image ) / ItemSpriteSheet.HD.size( image );
		width = width * k;
		height = height * k;
		updateVertices();
	}

	public void frame( int image ){
		if (GiltSheet.has( image )){
			//모드: 액체 황금으로 도금한 유물 (원래 그림과 같은 크기)
			texture = TextureCache.get( Assets.Sprites.ITEMS_GILT );
			hdAnim = -1;
			int x = GiltSheet.x( image ), y = GiltSheet.y( image ), w = Math.round( ItemSpriteSheet.film.width( GiltSheet.plain( image ) ) ), h = Math.round( ItemSpriteSheet.film.height( GiltSheet.plain( image ) ) );
			frame( x, y, w, h );
			perspectiveRaise = (h < 8 ? 5 + 8 - h : 5) / 16f;
			return;
		}
		if (image >= com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot.SPELL_IMAGE){
			//모드: 퀵슬롯에 넣은 마법(20x20)과 검술 기술(16x16)의 아이콘
			boolean art = image >= com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot.ART_IMAGE;
			int n = image - (art ? com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot.ART_IMAGE : com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot.SPELL_IMAGE), size = art ? 16 : 20, cols = art ? 8 : 10;
			texture = TextureCache.get( art ? Assets.Interfaces.HERO_ICONS : Assets.Interfaces.MAGE_SPELLS );
			hdAnim = -1;
			frame( n % cols * size, n / cols * size, size, size );
			perspectiveRaise = 5 / 16f;
			return;
		}
		if (ItemSpriteSheet.Craft.has( image )){
			//모드: 막대 장인이 조립한 마법 막대와 그 부품
			texture = TextureCache.get( Assets.Sprites.ITEMS_CRAFT );
			hdAnim = -1;
			frame( ItemSpriteSheet.Craft.rect( image ) );
			perspectiveRaise = 5 / 16f;
			return;
		}
		if (FoodSheet.has( image )){
			//모드: 현대 도시 음식·편의점 상품 (원작 아이템과 같은 1배 도트)
			texture = TextureCache.get( Assets.Sprites.ITEMS_FOOD );
			hdAnim = -1;
			frame( FoodSheet.rect( image ) );
			perspectiveRaise = (height < 8f ? 5 + 8 - height : 5) / 16f;
			return;
		}
		if (ItemSpriteSheet.HD.has( image )){
			//모드: 큰 그림(24x24 등)을 16x16 자리에 그려서 더 촘촘하게 보이게 함
			texture = TextureCache.get( Assets.Sprites.ITEMS_HD );
			hdAnim = ItemSpriteSheet.HD.frames( image ) > 1 ? image : -1;
			hdFrame = 0;
			hdFrame( image, 0 );
		} else {
			hdAnim = -1;
			texture = TextureCache.get( ItemSpriteSheet.getTex( image ) );
			frame( ItemSpriteSheet.getFrame( image ) );
		}

		//adds extra raise to very short items, so they are visible
		if (height < 8f){
			perspectiveRaise =  (5 + 8 - height) / 16f;
		}
	}
	
	public synchronized void glow( Glowing glowing ){
		this.glowing = glowing;
		if (glowing == null) resetColor();
	}

	@Override
	public void kill() {
		super.kill();
		if (emitter != null) {
			emitter.on = false;
			emitter.autoKill = true;
		}
		emitter = null;
	}

	private float[] shadowMatrix = new float[16];

	@Override
	protected void updateMatrix() {
		super.updateMatrix();
		Matrix.copy(matrix, shadowMatrix);
		Matrix.translate(shadowMatrix,
				(width() * (1f - shadowWidth)) / 2f,
				(height() * (1f - shadowHeight)) + shadowOffset);
		Matrix.scale(shadowMatrix, shadowWidth, shadowHeight);
	}

	@Override
	public void draw() {
		if (texture == null || (!dirty && buffer == null))
			return;

		if (renderShadow) {
			if (dirty) {
				((Buffer)verticesBuffer).position(0);
				verticesBuffer.put(vertices);
				if (buffer == null)
					buffer = new Vertexbuffer(verticesBuffer);
				else
					buffer.updateVertices(verticesBuffer);
				dirty = false;
			}

			NoosaScript script = NoosaScript.get();

			texture.bind();

			script.camera(camera());

			updateMatrix();

			script.uModel.valueM4(shadowMatrix);
			script.lighting(
					0, 0, 0, am * .6f,
					0, 0, 0, aa * .6f);

			script.drawQuad(buffer);
		}

		super.draw();

	}

	@Override
	public synchronized void update() {
		super.update();

		if (hdAnim != -1){
			int n = ItemSpriteSheet.HD.frames( hdAnim );
			int f = (int)(Game.timeTotal * ItemSpriteSheet.HD.fps( hdAnim )) % n;
			if (f != hdFrame){
				hdFrame = f;
				hdFrame( hdAnim, f );
			}
		}

		visible = (heap == null || heap.seen);

		if (emitter != null){
			emitter.visible = visible;
		}

		if (dropInterval > 0){
			shadowOffset -= speed.y * Game.elapsed * 0.8f;

			if ((dropInterval -= Game.elapsed) <= 0){

				speed.set(0);
				acc.set(0);
				shadowOffset = 0.25f;
				place(heap.pos);

				if (visible) {

					if (Dungeon.level.water[heap.pos]) {
						GameScene.ripple(heap.pos);
					}

					if (Dungeon.level.water[heap.pos]) {
						Sample.INSTANCE.play( Assets.Sounds.WATER, 0.8f, Random.Float( 1f, 1.45f ) );
					} else if (Dungeon.level.map[heap.pos] == Terrain.EMPTY_SP) {
						Sample.INSTANCE.play( Assets.Sounds.STURDY, 0.8f, Random.Float( 1.16f, 1.25f ) );
					} else if (Dungeon.level.map[heap.pos] == Terrain.GRASS
							|| Dungeon.level.map[heap.pos] == Terrain.EMBERS
							|| Dungeon.level.map[heap.pos] == Terrain.FURROWED_GRASS){
						Sample.INSTANCE.play( Assets.Sounds.GRASS, 0.8f, Random.Float( 1.16f, 1.25f ) );
					} else if (Dungeon.level.map[heap.pos] == Terrain.HIGH_GRASS) {
						Sample.INSTANCE.play( Assets.Sounds.STEP, 0.8f, Random.Float( 1.16f, 1.25f ) );
					} else {
						Sample.INSTANCE.play( Assets.Sounds.STEP, 0.8f, Random.Float( 1.16f, 1.25f ));
					}
				}
			}
		}

		if (visible && glowing != null) {
			if (glowUp && (phase += Game.elapsed) > glowing.period) {
				
				glowUp = false;
				phase = glowing.period;
				
			} else if (!glowUp && (phase -= Game.elapsed) < 0) {
				
				glowUp = true;
				phase = 0;
				if (glowing.color2 != -1) glowAlt = !glowAlt;
				
			}
			
			float value = glowing.min + phase / glowing.period * (glowing.max - glowing.min);
			
			rm = gm = bm = 1 - value;
			if (glowing.rainbow){
				//모드: 무지갯빛이 천천히 돌며 은은하게 빛남
				float h = (Game.timeTotal / glowing.rainbowCycle) % 1f * 6f;
				int i = (int) h;
				float f = h - i;
				float r, g, b;
				switch (i){
					case 0:  r = 1;     g = f;     b = 0;     break;
					case 1:  r = 1 - f; g = 1;     b = 0;     break;
					case 2:  r = 0;     g = 1;     b = f;     break;
					case 3:  r = 0;     g = 1 - f; b = 1;     break;
					case 4:  r = f;     g = 0;     b = 1;     break;
					default: r = 1;     g = 0;     b = 1 - f; break;
				}
				ra = r * value;
				ga = g * value;
				ba = b * value;
			} else if (glowing.color2 != -1 && glowAlt){
				ra = ((glowing.color2 >> 16) & 0xFF) / 255f * value;
				ga = ((glowing.color2 >> 8) & 0xFF) / 255f * value;
				ba = (glowing.color2 & 0xFF) / 255f * value;
			} else {
				ra = glowing.red * value;
				ga = glowing.green * value;
				ba = glowing.blue * value;
			}
		}
	}

	public static int pick( int index, int x, int y ) {
		SmartTexture tx = TextureCache.get(ItemSpriteSheet.getTex(index));
		if (index >= ItemSpriteSheet.CUSTOM_THRESHOLD){
			index -= ItemSpriteSheet.CUSTOM_THRESHOLD;
		}
		int rows = tx.width / SIZE;
		int row = index / rows;
		int col = index % rows;
		return tx.getPixel( col * SIZE + x, row * SIZE + y );
	}
	
	public static class Glowing {
		
		public int color;
		public float red;
		public float green;
		public float blue;
		public float period;

		//모드: 두 색을 번갈아 빛내기(정령 둘), 은은한 바탕빛(min)·최대 세기(max)
		public int color2 = -1;
		public float min = 0f;
		public float max = 0.6f;
		//모드: 무지갯빛으로 색이 돌며 빛남 (rainbowCycle 초에 한 바퀴)
		public boolean rainbow = false;
		public float rainbowCycle = 4f;
		
		public Glowing( int color ) {
			this( color, 1f );
		}
		
		public Glowing( int color, float period ) {

			this.color = color;

			red = (color >> 16) / 255f;
			green = ((color >> 8) & 0xFF) / 255f;
			blue = (color & 0xFF) / 255f;
			
			this.period = period;
		}
	}
}
