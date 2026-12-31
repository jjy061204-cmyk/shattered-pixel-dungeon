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

package com.shatteredpixel.shatteredpixeldungeon.scenes;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.Chrome;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.GamesInProgress;
import com.shatteredpixel.shatteredpixeldungeon.effects.BadgeBanner;
import com.shatteredpixel.shatteredpixeldungeon.effects.Flare;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Amulet;
import com.shatteredpixel.shatteredpixeldungeon.levels.DimensionChapter;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.StyledButton;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Music;
import com.watabou.noosa.tweeners.Delayer;
import com.watabou.utils.Random;
import com.watabou.utils.RectF;

public class AmuletScene extends PixelScene {
	
	private static final int WIDTH			= 120;
	//모드: 글과 단추를 다른 창과 같은 크기로 (원작은 글 8·단추 글 9·높이 20 — 글이 길고 단추가 셋이라 화면을 꽉 채웠음, 01-01 사용자 요청)
	private static final int TEXT_SIZE		= 6;
	private static final int BTN_TEXT		= 7;
	private static final int BTN_HEIGHT		= 16;
	private static final float SMALL_GAP	= 2;
	private static final float LARGE_GAP	= 8;
	
	public static boolean noText = false;
	
	private Image amulet;

	{
		inGameScene = true;
	}

	StyledButton btnExit = null;
	StyledButton btnStay = null;
	//모드: 역행을 시작함 (20층 임프의 상점부터)
	StyledButton btnAscend = null;
	
	@Override
	public void create() {
		super.create();
		
		RenderedTextBlock text = null;
		if (!noText) {
			text = renderTextBlock( Messages.get(this, "text"), TEXT_SIZE );
			text.maxWidth( PixelScene.landscape() ? 2*WIDTH-4 : WIDTH);
		}
		
		amulet = new Image( Assets.Sprites.AMULET );
		add( amulet );

		btnExit = new StyledButton(Chrome.Type.GREY_BUTTON_TR, Messages.get(this, "exit"), BTN_TEXT ) {
			@Override
			protected void onClick() {
				Dungeon.win( Amulet.class );
				Dungeon.deleteGame( GamesInProgress.curSlot, true );
				Badges.saveGlobal();
				btnExit.enable(false);
				btnStay.enable(false);
				if (btnAscend != null) btnAscend.enable(false);

				AmuletScene.this.add(new Delayer(0.1f){
					@Override
					protected void onComplete() {
						if (BadgeBanner.isShowingBadges()){
							AmuletScene.this.add(new Delayer(3f){
								@Override
								protected void onComplete() {
									Game.switchScene( RankingsScene.class );
								}
							});
						} else {
							Game.switchScene( RankingsScene.class );
						}
					}
				});
				Music.INSTANCE.playTracks(
						new String[]{Assets.Music.THEME_2, Assets.Music.THEME_1},
						new float[]{1, 1},
						false);
			}
		};
		btnExit.icon(new ItemSprite(ItemSpriteSheet.AMULET));
		btnExit.setSize( WIDTH, BTN_HEIGHT );
		add( btnExit );
		
		btnStay = new StyledButton(Chrome.Type.GREY_BUTTON_TR, Messages.get(this, "stay"), BTN_TEXT ) {
			@Override
			protected void onClick() {
				onBackPressed();
				btnExit.enable(false);
				btnStay.enable(false);
				if (btnAscend != null) btnAscend.enable(false);
			}
		};
		btnStay.icon(Icons.CLOSE.get());
		btnStay.setSize( WIDTH, BTN_HEIGHT );
		add( btnStay );

		if (DimensionChapter.canLeap()){
			btnAscend = new StyledButton(Chrome.Type.GREY_BUTTON_TR, Messages.get(this, "ascend"), BTN_TEXT ) {
				@Override
				protected void onClick() {
					if (!btnExit.isActive()) return;
					btnExit.enable(false);
					btnStay.enable(false);
					btnAscend.enable(false);
					DimensionChapter.leap();
				}
			};
			btnAscend.icon(Icons.STAIRS.get());
			btnAscend.setSize( WIDTH, BTN_HEIGHT );
			add( btnAscend );
		}
		RectF insets = getCommonInsets();
		int w = (int) (Camera.main.width - insets.left + insets.right);
		int h = (int) (Camera.main.height - insets.top + insets.bottom);

		StyledButton[] btns = btnAscend == null ? new StyledButton[]{ btnExit, btnStay } : new StyledButton[]{ btnExit, btnAscend, btnStay };
		float bw = 0;
		for (StyledButton b : btns) bw = Math.max( bw, b.reqWidth() + 6 );
		//가로 화면에서는 한 줄로, 들어가지 않으면 위아래로
		boolean row = landscape() && btns.length * (bw + SMALL_GAP) <= w - 8;
		if (!row) bw = Math.min( WIDTH, Math.max( bw, 100 ) );
		float btnsHeight = row ? BTN_HEIGHT : btns.length * (BTN_HEIGHT + SMALL_GAP) - SMALL_GAP;

		float height = amulet.height + LARGE_GAP + btnsHeight;
		if (text != null) height += text.height() + LARGE_GAP;

		amulet.x = insets.left + (w - amulet.width) / 2;
		amulet.y = insets.top + (h - height) / 2;
		align(amulet);

		float top = amulet.y + amulet.height + LARGE_GAP;
		if (text != null){
			text.setPos(insets.left + (w - text.width()) / 2, top);
			align(text);
			add(text);
			top = text.bottom() + LARGE_GAP;
		}

		float left = insets.left + (w - (row ? btns.length * (bw + SMALL_GAP) - SMALL_GAP : bw)) / 2;
		for (StyledButton b : btns){
			b.setRect( left, top, bw, BTN_HEIGHT );
			align(b);
			if (row) left += bw + SMALL_GAP;
			else     top += BTN_HEIGHT + SMALL_GAP;
		}

		new Flare( 8, 48 ).color( 0xFFDDBB, true ).show( amulet, 0 ).angularSpeed = +30;
		
		fadeIn();
	}
	
	@Override
	protected void onBackPressed() {
		if (btnExit.isActive()) {
			InterlevelScene.mode = InterlevelScene.Mode.CONTINUE;
			Game.switchScene(InterlevelScene.class);
		}
	}
	
	private float timer = 0;
	
	@Override
	public void update() {
		super.update();
		
		if ((timer -= Game.elapsed) < 0) {
			timer = Random.Float( 0.5f, 5f );
			
			Speck star = (Speck)recycle( Speck.class );
			star.reset( 0, amulet.x + 10.5f, amulet.y + 5.5f, Speck.DISCOVER );
			add( star );
		}
	}
}
