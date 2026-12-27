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

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.Chrome;
import com.shatteredpixel.shatteredpixeldungeon.SPDAction;
import com.shatteredpixel.shatteredpixeldungeon.effects.ShadowBox;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.watabou.input.KeyBindings;
import com.watabou.input.KeyEvent;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.PointerArea;
import com.watabou.utils.PlatformSupport;
import com.watabou.utils.Point;
import com.watabou.utils.RectF;
import com.watabou.utils.Signal;

public class Window extends Group implements Signal.Listener<KeyEvent> {

	protected int width;
	protected int height;

	protected int xOffset;
	protected int yOffset;
	
	protected PointerArea blocker;
	protected ShadowBox shadow;
	protected NinePatch chrome;
	//모드: 어나더 마스터의 비단 바탕 (useMasterSilk)
	protected com.shatteredpixel.shatteredpixeldungeon.ui.MasterSilk silk;

	public static final int WHITE = 0xFFFFFF;
	public static final int TITLE_COLOR = 0xFFFF44;
	public static final int SHPX_COLOR = 0x33BB33;
	
	public Window() {
		this( 0, 0, Chrome.get( Chrome.Type.WINDOW ) );
	}
	
	public Window( int width, int height ) {
		this( width, height, Chrome.get( Chrome.Type.WINDOW ) );
	}

	public Window( int width, int height, NinePatch chrome ) {
		super();
		
		blocker = new PointerArea( 0, 0, PixelScene.uiCamera.width, PixelScene.uiCamera.height ) {
			@Override
			protected void onClick( PointerEvent event ) {
				if (Window.this.parent != null && !Window.this.chrome.overlapsScreenPoint(
					(int) event.current.x,
					(int) event.current.y )) {
					
					onBackPressed();
				}
			}
		};
		blocker.camera = PixelScene.uiCamera;
		add( blocker );
		
		this.chrome = chrome;

		this.width = width;
		this.height = height;

		shadow = new ShadowBox();
		shadow.am = 0.5f;
		shadow.camera = PixelScene.uiCamera.visible ?
				PixelScene.uiCamera : Camera.main;
		add( shadow );

		chrome.x = -chrome.marginLeft();
		chrome.y = -chrome.marginTop();
		chrome.size(
			width - chrome.x + chrome.marginRight(),
			height - chrome.y + chrome.marginBottom() );
		add( chrome );

		RectF insets = Game.platform.getSafeInsets(PlatformSupport.INSET_BLK);
		int screenW = (int)(Game.width - insets.left - insets.right);
		int screenH = (int)(Game.height - insets.top - insets.bottom);
		
		camera = new Camera( 0, 0,
			(int)chrome.width,
			(int)chrome.height,
			PixelScene.defaultZoom );
		camera.x = (int)(insets.left + (screenW - camera.width * camera.zoom) / 2);
		camera.y = (int)(insets.top + (screenH - camera.height * camera.zoom) / 2);
		camera.y -= yOffset * camera.zoom;
		camera.scroll.set( chrome.x, chrome.y );
		Camera.add( camera );

		shadow.boxRect(
				camera.x / camera.zoom,
				camera.y / camera.zoom,
				chrome.width(), chrome.height );

		KeyEvent.addKeyListener( this );
	}
	
	public void resize( int w, int h ) {
		this.width = w;
		this.height = h;
		
		chrome.size(
			width + chrome.marginHor(),
			height + chrome.marginVer() );
		layoutSilk();
		
		RectF insets = Game.platform.getSafeInsets(PlatformSupport.INSET_BLK);
		int screenW = (int)(Game.width - insets.left - insets.right);
		int screenH = (int)(Game.height - insets.top - insets.bottom);

		camera.zoom = fitZoom( chrome.width, chrome.height, screenW, screenH );
		camera.resize( (int)chrome.width, (int)chrome.height );

		camera.x = (int)(screenW - camera.screenWidth()) / 2;
		camera.x += insets.left;
		camera.x += xOffset * camera.zoom;

		camera.y = (int)(screenH - camera.screenHeight()) / 2;
		camera.y += insets.top;
		camera.y += yOffset * camera.zoom;

		layoutShadow();
	}

	public Point getOffset(){
		return new Point(xOffset, yOffset);
	}

	private void layoutShadow(){
		float z = PixelScene.defaultZoom, k = camera.zoom / z;
		shadow.boxRect( camera.x / z, camera.y / z, chrome.width() * k, chrome.height * k );
	}

	//모드: 글이 길거나 단추가 많아 화면 밖으로 나가는 창은 화면에 들어올 만큼만 조금 작게 보여 줌 (평소에는 원작과 같은 크기)
	protected float fitZoom( float w, float h, int screenW, int screenH ){
		float z = PixelScene.defaultZoom;
		if (chrome.marginHor() <= 0 || w <= 0 || h <= 0) return z;   //테두리 없는 전체 화면 창
		float max = Math.min( screenW / w, screenH / h );
		if (max >= z) return z;
		return Math.max( 1f, z >= 5 ? (float) Math.floor( max ) : (float) Math.floor( max * 4 ) / 4f );
	}

	public final void offset( Point offset ){
		offset(offset.x, offset.y);
	}

	//windows with scroll panes will likely need to override this and refresh them when offset changes
	public void offset( int xOffset, int yOffset ){
		camera.x -= this.xOffset * camera.zoom;
		this.xOffset = xOffset;
		camera.x += xOffset * camera.zoom;

		camera.y -= this.yOffset * camera.zoom;
		this.yOffset = yOffset;
		camera.y += yOffset * camera.zoom;

		layoutShadow();
	}

	//ensures the window, with offset, does not go beyond a given margin
	public void boundOffsetWithMargin( int margin ){
		float x = camera.x / camera.zoom;
		float y = camera.y / camera.zoom;

		Camera sceneCam = PixelScene.uiCamera.visible ? PixelScene.uiCamera : Camera.main;

		int newXOfs = xOffset;
		if (newXOfs != 0) {
			if (x < margin) {
				newXOfs += margin - x;
			} else if (x + camera.width > sceneCam.width - margin) {
				newXOfs += (sceneCam.width - margin) - (x + camera.width);
			}
		}

		int newYOfs = yOffset;
		if (newYOfs != 0) {
			if (y < margin) {
				newYOfs += margin - y;
			} else if (y + camera.height > sceneCam.height - margin) {
				newYOfs += (sceneCam.height - margin) - (y + camera.height);
			}
		}

		offset(newXOfs, newYOfs);
	}
	
	public void hide() {
		if (parent != null) {
			parent.erase(this);
		}
		destroy();
	}
	
	@Override
	public void destroy() {
		super.destroy();
		
		Camera.remove( camera );
		KeyEvent.removeKeyListener( this );
	}

	@Override
	public boolean onSignal( KeyEvent event ) {
		if (event.pressed) {
			if (KeyBindings.getActionForKey( event ) == SPDAction.BACK
				|| KeyBindings.getActionForKey( event ) == SPDAction.WAIT){
				onBackPressed();
			}
		}
		
		return true;
	}
	
	public void onBackPressed() {
		hide();
	}


	//모드: 마스터라면 창 틀을 붉은 비단·금실 틀로 바꾸고 안쪽에 비단 무늬를 깖 (인벤토리·뽑기 창)
	protected void useMasterSilk(){
		if (silk != null || !com.shatteredpixel.shatteredpixeldungeon.ui.MasterSilk.on()) return;
		NinePatch n = Chrome.get( this instanceof com.shatteredpixel.shatteredpixeldungeon.windows.WndTabbed
				? Chrome.Type.MASTER_TAB_SET : Chrome.Type.MASTER_WINDOW );
		n.x = chrome.x;
		n.y = chrome.y;
		n.size( chrome.width, chrome.height );
		int idx = indexOf( chrome );
		replace( chrome, n );
		chrome = n;
		silk = new com.shatteredpixel.shatteredpixeldungeon.ui.MasterSilk( width, height );
		//틀 바로 위(내용보다 뒤)에 깖
		add( silk );
		members.remove( silk );
		members.add( idx + 1, silk );
		layoutSilk();
	}

	//비단 창 안의 붉은 단추를 모두 포도주빛으로 (처음 그리기 전에 한 번, 나중에 붙는 것은 add에서)
	private boolean silkStyled = false;
	private static void silkButtons( Group g ){
		for (int i = 0; i < g.length; i++){
			com.watabou.noosa.Gizmo m = g.member( i );
			if (m instanceof StyledButton) ((StyledButton) m).masterSilk();
			if (m instanceof Group) silkButtons( (Group) m );
		}
	}

	@Override
	public synchronized com.watabou.noosa.Gizmo add( com.watabou.noosa.Gizmo g ) {
		com.watabou.noosa.Gizmo r = super.add( g );
		if (silk != null && silkStyled){
			if (g instanceof StyledButton) ((StyledButton) g).masterSilk();
			if (g instanceof Group) silkButtons( (Group) g );
		}
		if (summonStyled){
			if (g instanceof StyledButton) ((StyledButton) g).summonStyle();
			if (g instanceof Group) summonButtons( (Group) g );
		}
		return r;
	}

	//모드: 소환사 창(SummonPane.windowChrome) 안의 붉은 단추를 남빛으로
	private boolean summonStyled = false;
	private static void summonButtons( Group g ){
		for (int i = 0; i < g.length; i++){
			com.watabou.noosa.Gizmo m = g.member( i );
			if (m instanceof StyledButton) ((StyledButton) m).summonStyle();
			if (m instanceof Group) summonButtons( (Group) m );
		}
	}

	@Override
	public synchronized void update() {
		if (!summonStyled && chrome instanceof SummonPane.Frame){
			summonStyled = true;
			summonButtons( this );
		}
		if (silk != null && !silkStyled){
			silkStyled = true;
			silkButtons( this );
		}
		super.update();
	}

	protected void layoutSilk(){
		if (silk != null) silk.place( 0, 0, width, height );
	}
}
